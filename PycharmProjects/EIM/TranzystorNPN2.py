import numpy as np
import serial
import time
import matplotlib
import matplotlib.pyplot as plt
from pylab import *
import matplotlib.gridspec as gridspec  # Ważny import do zaawansowanego layoutu


#   Schemat podłączenia (zgodnie ze slajdem):
#   SPM -> Baza (B)
#   SEM2 -> Kolektor (C)
#   gnd -> Emiter (E)
#

def getMeasValue(ser_port, n_max, t_delay, order, prec):
    """
    Zwraca odczytaną wartość, czekając aż odczyt się ustabilizuje.
    (Ta funkcja jest identyczna jak w poprzednim skrypcie)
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
    ser = serial.Serial('COM9', 115200, timeout=5)
    print('Port opened')

    print('Trying to create file all_measurements.csv...')
    csv_file = open("all_measurements.csv", "w+")
    print('File opened')

    # === USTAWIENIA POMIARU (Identyczne jak wcześniej) ===
    parameterValues = [0.005, 0.01, 0.02, 0.04, 0.1]  # Prądy Ib [mA]
    setValues = [0.03, 0.08, 0.15, 0.3, 0.4, 0.5, 0.6, 0.75, 1, 2, 3, 5, 7, 9, 11]  # Napięcia Uce [V]

    noOfCurves = np.size(parameterValues)
    noOfPoints = np.size(setValues)

    measValues = np.zeros((noOfCurves, noOfPoints), dtype=float)
    measValues_2 = np.zeros((noOfCurves, noOfPoints), dtype=float)

    print('--- Starting measurements ---')

    # === PĘTLA POMIAROWA (Identyczna jak wcześniej) ===
    for j in range(0, noOfCurves):
        Ib = parameterValues[j]
        order = f'CURR {Ib}\n'
        ser.write(bytes(order, 'utf-8'))
        ser.readline()
        print(f'-------------\n Ustawiono Ib = {Ib * 1000} uA \n')
        time.sleep(3)

        for i in range(0, noOfPoints):
            Uce = setValues[i]
            order = f'VOLT2 {Uce}\n'
            ser.write(bytes(order, 'utf-8'))
            ser.readline()
            time.sleep(1)

            meas_Ic = getMeasValue(ser, 40, 0.2, b'MEAS:CURR? (@2)\n', 0.0001)
            measValues[j, i] = -meas_Ic

            ser.write(b'MEAS:VOLT? (@3)\n')
            line = ser.readline()
            meas_Ube = float(line)
            measValues_2[j, i] = meas_Ube

            print(f'  Dla Uce={Uce} V: Ic={-meas_Ic} mA,  Ube={meas_Ube} V')

    print('--- Measurements finished ---')

    ser.write(b'CURR 0.0001\n')
    ser.readline()
    ser.write(b'VOLT2 0.000\n')
    ser.readline()

    # === ZAPIS DO PLIKU CSV (Identyczny jak wcześniej) ===
    print('Writing data to all_measurements.csv ...')
    csv_file.write('Ib_set_mA,Uce_set_V,Ic_meas_mA,Ube_meas_V\n')
    for j in range(noOfCurves):
        for i in range(noOfPoints):
            csv_file.write(f'{parameterValues[j]},{setValues[i]},{measValues[j, i]},{measValues_2[j, i]}\n')
    print('Data written to CSV.')

    # === NOWA SEKSCJA: RYSOWANIE WYKRESU CZTEROĆWIARTKOWEGO ===

    print('Generating four-quadrant plot...')

    # Ustawienie rozmiaru całego okna
    fig = plt.figure(figsize=(12, 9))
    fig.suptitle('Rodzina charakterystyk czteroćwiartkowych', fontsize=18)

    # Definiowanie siatki (GridSpec)
    # Chcemy, aby główne osie (Ic, Uce) były większe
    # Proporcje 2:1 dla wysokości (Ic > Ube/Ib) i 2:1 dla szerokości (Uce > Ube/Ib)
    gs = gridspec.GridSpec(2, 2, width_ratios=[1, 2], height_ratios=[2, 1])

    # Tworzenie 4 osi w odpowiednich miejscach siatki
    ax_wyj = fig.add_subplot(gs[0, 1])  # Wyjściowa (góra-prawo)
    ax_prz = fig.add_subplot(gs[0, 0])  # Przejściowa (góra-lewo)
    ax_wej = fig.add_subplot(gs[1, 0])  # Wejściowa (dół-lewo)
    ax_zwr = fig.add_subplot(gs[1, 1])  # Zwrotna (dół-prawo)

    # --- 1. Charakterystyka WYJŚCIOWA (góra-prawo) ---
    # Ic = f(Uce), param: Ib
    for j in range(noOfCurves):
        ax_wyj.plot(setValues, measValues[j, :], marker='.', label=f'Ib={parameterValues[j] * 1000:.0f} uA')
    ax_wyj.set_ylabel('Ic [mA]')
    ax_wyj.set_xlabel('Uce [V]')
    ax_wyj.xaxis.set_label_position('top')
    ax_wyj.xaxis.tick_top()
    ax_wyj.yaxis.set_label_position('right')
    ax_wyj.yaxis.tick_right()
    ax_wyj.grid(True)
    ax_wyj.legend(fontsize='small')

    # --- 2. Charakterystyka PRZEJŚCIOWA (góra-lewo) ---
    # Ic = f(Ib), param: Uce
    for i in range(noOfPoints):
        # Rysujemy tylko co 3-cią krzywą, żeby nie było tłoku
        if i % 3 == 0:
            ax_prz.plot(parameterValues, measValues[:, i], marker='.',
                        label=f'Uce={setValues[i]} V')
    ax_prz.set_ylabel('Ic [mA]')
    ax_prz.set_xlabel('Ib [mA]')
    ax_prz.invert_xaxis()  # Odwrócenie osi Ib (zgodnie ze slajdem)
    ax_prz.xaxis.set_label_position('top')
    ax_prz.xaxis.tick_top()
    ax_prz.grid(True)
    # ax_prz.legend(fontsize='small') # Zwykle za dużo linii, by pokazać legendę

    # --- 3. Charakterystyka WEJŚCIOWA (dół-lewo) ---
    # Ib = f(Ube), param: Uce
    for i in range(noOfPoints):
        if i % 3 == 0:  # Też rysujemy co 3-cią
            ax_wej.plot(measValues_2[:, i], parameterValues, marker='.',
                        label=f'Uce={setValues[i]} V')
    ax_wej.set_ylabel('Ib [mA]')
    ax_wej.set_xlabel('Ube [V]')
    ax_wej.invert_xaxis()  # Odwrócenie osi Ube
    ax_wej.invert_yaxis()  # Odwrócenie osi Ib
    ax_wej.grid(True)
    # ax_wej.legend(fontsize='small')

    # --- 4. Charakterystyka ZWROTNA (dół-prawo) ---
    # Ube = f(Uce), param: Ib
    for j in range(noOfCurves):
        ax_zwr.plot(setValues, measValues_2[j, :], marker='.',
                    label=f'Ib={parameterValues[j] * 1000:.0f} uA')
    ax_zwr.set_ylabel('Ube [V]')
    ax_zwr.set_xlabel('Uce [V]')
    ax_zwr.invert_yaxis()  # Odwrócenie osi Ube
    ax_zwr.yaxis.set_label_position('right')
    ax_zwr.yaxis.tick_right()
    ax_zwr.grid(True)

    # --- RĘCZNE DOPASOWANIE LIMITÓW OSI (Kluczowy krok!) ---

    # Znajdź globalne min/max dla osi
    ic_min, ic_max = 0, np.max(measValues) * 1.1
    uce_min, uce_max = 0, np.max(setValues)
    ib_min, ib_max = 0, np.max(parameterValues) * 1.1
    ube_min, ube_max = np.min(measValues_2) * 0.95, np.max(measValues_2) * 1.05

    # Ustawianie limitów
    ax_wyj.set_ylim(ic_min, ic_max)
    ax_wyj.set_xlim(uce_min, uce_max)

    ax_prz.set_ylim(ic_min, ic_max)
    ax_prz.set_xlim(ib_max, ib_min)  # Odwrócone

    ax_wej.set_ylim(ib_max, ib_min)  # Odwrócone
    ax_wej.set_xlim(ube_max, ube_min)  # Odwrócone

    ax_zwr.set_ylim(ube_max, ube_min)  # Odwrócone
    ax_zwr.set_xlim(uce_min, uce_max)

    # Ukrycie nakładających się etykiet
    plt.setp(ax_prz.get_yticklabels(), visible=False)
    plt.setp(ax_zwr.get_xticklabels(), visible=False)
    plt.setp(ax_wej.get_xticklabels(), visible=False)
    plt.setp(ax_wej.get_yticklabels(), visible=False)

    # Drobne poprawki layoutu
    gs.tight_layout(fig, rect=[0.05, 0.05, 0.95, 0.93])

    # Pokaż wykres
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