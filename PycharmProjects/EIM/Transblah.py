import numpy as np
import serial
import time
import matplotlib
import matplotlib.pyplot as plt
from pylab import *
import matplotlib.gridspec as gridspec


#   Schemat podłączenia TRANSOPTORA:
#
#   SPM -> Anoda diody wejściowej (A)
#   SEM2 -> Kolektor tranzystora wyjściowego (C)
#   gnd -> Katoda diody (K) ORAZ Emiter tranzystora (E)
#

def getMeasValue(ser_port, n_max, t_delay, order, prec):
    """
    Zwraca odczytaną wartość, czekając aż odczyt się ustabilizuje.
    (Funkcja bez zmian)
    """
    _startTime = time.time()
    _n = 0
    _meas = 0
    _pMeas = 0;
    while _n < n_max:
        time.sleep(t_delay)
        ser_port.write(order)
        _line = ser_port.readline()
        _pMeas = _meas
        try:
            _meas = float(_line)
        except ValueError:
            print(f"Błąd konwersji: odebrano '{_line.decode.strip()}', próba ponowna.")
            _n += 1
            continue
        print(f"    --- n = {_n} meas = {_meas}")
        if (np.abs(_pMeas - _meas) < prec):
            print('  --prec achieved\n')
            break
        _n = _n + 1
    if _n == n_max:
        print('  --timeout achieved\n')
    _endTime = time.time()
    print(f"  --time elpsed = {(_endTime - _startTime)}")
    return _meas


# --- Zmienne globalne do obsługi plików ---
ser = None
csv_file = None

try:
    print('Trying to open port COM6...')
    # *** ZMIEŃ 'COM6' NA SWÓJ PORT ***
    ser = serial.Serial('COM6', 115200, timeout=5)
    print('Port opened')

    print('Trying to create file transoptor_measurements.csv...')
    csv_file = open("transoptor_measurements.csv", "w")
    print('File opened')

    # === USTAWIENIA POMIARU ===
    # Parametr (prądy diody If) [mA]
    parameterValues = [1.0, 2.0, 5.0, 10.0, 15.0]
    # Oś X (napięcia kolektor-emiter Uce) [V]
    setValues = [0.03, 0.08, 0.15, 0.3, 0.4, 0.5, 0.6, 0.75, 1, 2, 3, 5, 7, 9, 11]

    noOfCurves = np.size(parameterValues)
    noOfPoints = np.size(setValues)

    # measValues przechowuje prąd kolektora Ic [mA]
    measValues = np.zeros((noOfCurves, noOfPoints), dtype=float)
    # measValues_2 przechowuje napięcie diody Uf [V]
    measValues_2 = np.zeros((noOfCurves, noOfPoints), dtype=float)

    print('--- Starting measurements ---')

    for j in range(0, noOfCurves):
        # Zmieniono 'Ib' na 'If'
        If = parameterValues[j]
        order = f'CURR {If}\n'
        ser.write(bytes(order, 'utf-8'))
        ser.readline()
        # Zmieniono 'Ib' na 'If' w tekście
        print(f'-------------\n Ustawiono If = {If} mA \n')
        time.sleep(3)

        for i in range(0, noOfPoints):
            Uce = setValues[i]
            order = f'VOLT2 {Uce}\n'
            ser.write(bytes(order, 'utf-8'))
            ser.readline()
            time.sleep(1)

            meas_Ic = getMeasValue(ser, 40, 0.2, b'MEAS:CURR? (@2)\n', 0.0001)
            measValues[j, i] = -meas_Ic

            ser.write(b'MEAS:VOLT? (@3)\n')  # Pomiar napięcia na SPM (czyli na diodzie)
            line = ser.readline()
            # Zmieniono 'meas_Ube' na 'meas_Uf'
            meas_Uf = float(line)
            measValues_2[j, i] = meas_Uf

            # Zmieniono 'Ube' na 'Uf' w tekście
            print(f'  Dla Uce={Uce} V: Ic={-meas_Ic} mA,  Uf={meas_Uf} V')

    print('--- Measurements finished ---')

    ser.write(b'CURR 0.0001\n')
    ser.readline()
    ser.write(b'VOLT2 0.000\n')
    ser.readline()

    # === ZAPIS DO PLIKU CSV ===
    print('Writing data to transoptor_measurements.csv ...')
    # Zmieniono nagłówki
    csv_file.write('If_set_mA,Uce_set_V,Ic_meas_mA,Uf_meas_V\n')
    for j in range(noOfCurves):
        for i in range(noOfPoints):
            csv_file.write(f'{parameterValues[j]},{setValues[i]},{measValues[j, i]},{measValues_2[j, i]}\n')
    print('Data written to CSV.')

    # === RYSOWANIE WYKRESU CZTEROĆWIARTKOWEGO ===

    print('Generating four-quadrant plot...')

    fig = plt.figure(figsize=(12, 9))
    # Zmieniono tytuł
    fig.suptitle('Rodzina charakterystyk transoptora', fontsize=18)

    gs = gridspec.GridSpec(2, 2, width_ratios=[1, 2], height_ratios=[2, 1])

    ax_wyj = fig.add_subplot(gs[0, 1])  # Wyjściowa (góra-prawo)
    ax_prz = fig.add_subplot(gs[0, 0])  # Przejściowa (góra-lewo)
    ax_wej = fig.add_subplot(gs[1, 0])  # Wejściowa (dół-lewo)
    ax_zwr = fig.add_subplot(gs[1, 1])  # Zwrotna (dół-prawo)

    # --- 1. Charakterystyka WYJŚCIOWA (góra-prawo) ---
    # Ic = f(Uce), param: If
    for j in range(noOfCurves):
        # Zmieniono etykietę
        ax_wyj.plot(setValues, measValues[j, :], marker='.', label=f'If={parameterValues[j]} mA')
    ax_wyj.set_ylabel('Ic [mA]')
    ax_wyj.set_xlabel('Uce [V]')
    ax_wyj.xaxis.set_label_position('top')
    ax_wyj.xaxis.tick_top()
    ax_wyj.yaxis.set_label_position('right')
    ax_wyj.yaxis.tick_right()
    ax_wyj.grid(True)
    ax_wyj.legend(fontsize='small')

    # --- 2. Charakterystyka PRZEJŚCIOWA (góra-lewo) ---
    # Ic = f(If), param: Uce
    for i in range(noOfPoints):
        if i % 3 == 0:
            ax_prz.plot(parameterValues, measValues[:, i], marker='.',
                        label=f'Uce={setValues[i]} V')
    ax_prz.set_ylabel('Ic [mA]')
    # Zmieniono etykietę osi
    ax_prz.set_xlabel('If [mA]')
    ax_prz.invert_xaxis()
    ax_prz.xaxis.set_label_position('top')
    ax_prz.xaxis.tick_top()
    ax_prz.grid(True)

    # --- 3. Charakterystyka WEJŚCIOWA (dół-lewo) ---
    # If = f(Uf), param: Uce
    for i in range(noOfPoints):
        if i % 3 == 0:
            # Zmieniono 'measValues_2' (Uf)
            ax_wej.plot(measValues_2[:, i], parameterValues, marker='.',
                        label=f'Uce={setValues[i]} V')
    # Zmieniono etykiety osi
    ax_wej.set_ylabel('If [mA]')
    ax_wej.set_xlabel('Uf [V]')
    ax_wej.invert_xaxis()
    ax_wej.invert_yaxis()
    ax_wej.grid(True)

    # --- 4. Charakterystyka ZWROTNA (dół-prawo) ---
    # Uf = f(Uce), param: If
    for j in range(noOfCurves):
        # Zmieniono 'measValues_2' (Uf) i etykietę
        ax_zwr.plot(setValues, measValues_2[j, :], marker='.',
                    label=f'If={parameterValues[j]} mA')
    # Zmieniono etykietę osi
    ax_zwr.set_ylabel('Uf [V]')
    ax_zwr.set_xlabel('Uce [V]')
    ax_zwr.invert_yaxis()
    ax_zwr.yaxis.set_label_position('right')
    ax_zwr.yaxis.tick_right()
    ax_zwr.grid(True)

    # --- RĘCZNE DOPASOWANIE LIMITÓW OSI ---
    ic_min, ic_max = 0, np.max(measValues) * 1.1
    uce_min, uce_max = 0, np.max(setValues)
    # Zmieniono 'ib_min/max' na 'if_min/max'
    if_min, if_max = 0, np.max(parameterValues) * 1.1
    # Zmieniono 'ube_min/max' na 'uf_min/max'
    uf_min, uf_max = np.min(measValues_2) * 0.95, np.max(measValues_2) * 1.05

    ax_wyj.set_ylim(ic_min, ic_max)
    ax_wyj.set_xlim(uce_min, uce_max)

    # Zmieniono 'if_max/min'
    ax_prz.set_ylim(ic_min, ic_max)
    ax_prz.set_xlim(if_max, if_min)  # Odwrócone

    # Zmieniono 'if_max/min' i 'uf_max/min'
    ax_wej.set_ylim(if_max, if_min)  # Odwrócone
    ax_wej.set_xlim(uf_max, uf_min)  # Odwrócone

    # Zmieniono 'uf_max/min'
    ax_zwr.set_ylim(uf_max, uf_min)  # Odwrócone
    ax_zwr.set_xlim(uce_min, uce_max)

    plt.setp(ax_prz.get_yticklabels(), visible=False)
    plt.setp(ax_zwr.get_xticklabels(), visible=False)
    plt.setp(ax_wej.get_xticklabels(), visible=False)
    plt.setp(ax_wej.get_yticklabels(), visible=False)

    gs.tight_layout(fig, rect=[0.05, 0.05, 0.95, 0.93])

    plt.show()


finally:
    if ser and ser.is_open:
        ser.write(b'CURR 0.0001\n')
        ser.readline()
        ser.write(b'VOLT2 0.000\n')
        ser.readline()
        ser.close()
        print('Port closed')
    else:
        print('------------------------------  PORT NIE ZOSTAŁ OTWARTY! ------------------------')

    if csv_file and not csv_file.closed:
        csv_file.close()
        print('File closed')
    else:
        if ser and ser.is_open:
            print('---------------------- PLIK NIE ZOSTAŁ OTWARTY! -------------------------------')