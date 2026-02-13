import numpy as np
import serial
import time
import matplotlib
import matplotlib.pyplot as plt
from pylab import *


#   Schemat podłączenia (zgodnie ze slajdem):
#
#   SPM -> Baza (B)
#   SEM2 -> Kolektor (C)
#   gnd -> Emiter (E)
#

def getMeasValue(ser_port, n_max, t_delay, order, prec):
    """
    Zwraca odczytaną wartość, czekając aż odczyt się ustabilizuje.
    ser_port: obiekt portu szeregowego
    n_max: maksymalna liczba prób
    t_delay: opóźnienie między próbami [s]
    order: komenda pomiarowa (bity)
    prec: wymagana precyzja (różnica między pomiarami)
    """
    _startTime = time.time()
    _n = 0
    _meas = 0
    _pMeas = 0;
    while _n < n_max:
        time.sleep(t_delay)  # [s]

        ser_port.write(order)
        _line = ser_port.readline()
        _pMeas = _meas
        try:
            _meas = float(_line)
        except ValueError:
            print(f"Błąd konwersji: odebrano '{_line.decode.strip()}', próba ponowna.")
            _n += 1
            continue  # Pomiń resztę pętli i spróbuj ponownie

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
    ser = serial.Serial('COM9', 115200)
    print('Port opened')

    print('Trying to create file all_measurements.csv...')
    csv_file = open("all_measurements.csv", "w+")
    print('File opened')

    # === USTAWIENIA POMIARU ===

    # TUTAJ ZMIENIASZ PRĄDY BAZY (Ib) [w miliamperach, mA]
    parameterValues = [0.005, 0.01, 0.02, 0.04, 0.1]

    # TUTAJ ZMIENIASZ NAPIĘCIA KOLEKTOR-EMITER (Uce) [w woltach, V]
    setValues = [0.03, 0.08, 0.15, 0.3, 0.4, 0.5, 0.6, 0.75, 1, 2, 3, 5, 7, 9, 11]

    # === KONIEC USTAWIEŃ ===


    noOfCurves = np.size(parameterValues)
    noOfPoints = np.size(setValues)

    # Macierze na wyniki pomiarów
    # measValues przechowuje prąd kolektora Ic [mA]
    measValues = np.zeros((noOfCurves, noOfPoints), dtype=float)
    # measValues_2 przechowuje napięcie baza-emiter Ube [V]
    measValues_2 = np.zeros((noOfCurves, noOfPoints), dtype=float)

    print('--- Starting measurements ---')

    for j in range(0, noOfCurves):
        Ib = parameterValues[j]
        order = f'CURR {Ib}\n'
        ser.write(bytes(order, 'utf-8'))
        ser.readline()  # Odczytanie potwierdzenia

        print(f'-------------\n Ustawiono Ib = {Ib * 1000} uA \n')
        time.sleep(3)  # Czas na stabilizację prądu bazy

        for i in range(0, noOfPoints):
            Uce = setValues[i]
            order = f'VOLT2 {Uce}\n'
            ser.write(bytes(order, 'utf-8'))
            ser.readline()  # Odczytanie potwierdzenia

            time.sleep(1)  # Czas na stabilizację napięcia kolektora

            # Pomiar prądu kolektora Ic
            meas_Ic = getMeasValue(ser, 40, 0.2, b'MEAS:CURR? (@2)\n', 0.0001)
            measValues[j, i] = meas_Ic  # Prąd wypływa, stąd zmiana znaku

            # Pomiar napięcia baza-emiter Ube
            ser.write(b'MEAS:VOLT? (@3)\n')
            line = ser.readline()
            meas_Ube = float(line)
            measValues_2[j, i] = meas_Ube

            print(f'  Dla Uce={Uce} V: Ic={-meas_Ic} mA,  Ube={meas_Ube} V')

    print('--- Measurements finished ---')

    # Resetowanie przyrządów do bezpiecznych wartości
    ser.write(b'CURR 0.0001\n')
    ser.readline()
    ser.write(b'VOLT2 0.000\n')
    ser.readline()

    # === ZAPIS DO PLIKU CSV (format tabelaryczny) ===
    print('Writing data to all_measurements.csv ...')
    csv_file.write('Ib_set_mA,Uce_set_V,Ic_meas_mA,Ube_meas_V\n')
    for j in range(noOfCurves):
        for i in range(noOfPoints):
            ib_val = parameterValues[j]
            uce_val = setValues[i]
            ic_val = measValues[j, i]
            ube_val = measValues_2[j, i]
            csv_file.write(f'{ib_val},{uce_val},{ic_val},{ube_val}\n')
    print('Data written to CSV.')

    # === RYSOWANIE WYKRESÓW ===

    # 1. Charakterystyka WYJŚCIOWA: Ic = f(Uce) dla Ib = const
    figure()
    fig, ax = plt.subplots()
    for j in range(0, noOfCurves):
        plt.plot(setValues, measValues[j, :], marker='x',
                 label=f'Ib = {parameterValues[j] * 1000} uA')
    ax.grid()
    ax.legend()
    ax.set_title('1. Charakterystyki Wyjściowe')
    ax.set_xlabel('Uce [V]')
    ax.set_ylabel('Ic [mA]')
    ax.axis([setValues[0], setValues[-1], 0, np.max(measValues) * 1.1])

    # 2. Charakterystyka WEJŚCIOWA: Ib = f(Ube) dla Uce = const
    figure()
    fig, ax = plt.subplots()
    for i in range(0, noOfPoints):
        # Oś X: kolumna 'i' z macierzy Ube (measValues_2)
        # Oś Y: cała tablica prądów bazy (parameterValues)
        plt.plot(measValues_2[:, i], parameterValues, marker='o',
                 label=f'Uce = {setValues[i]} V')
    ax.grid()
    ax.legend()
    ax.set_title('2. Charakterystyki Wejściowe')
    ax.set_xlabel('Ube [V]')
    ax.set_ylabel('Ib [mA]')

    # 3. Charakterystyka PRZEJŚCIOWA: Ic = f(Ib) dla Uce = const
    figure()
    fig, ax = plt.subplots()
    for i in range(0, noOfPoints):
        # Oś X: cała tablica prądów bazy (parameterValues)
        # Oś Y: kolumna 'i' z macierzy Ic (measValues)
        plt.plot(parameterValues, measValues[:, i], marker='s',
                 label=f'Uce = {setValues[i]} V')
    ax.grid()
    ax.legend()
    ax.set_title('3. Charakterystyki Przejściowe')
    ax.set_xlabel('Ib [mA]')
    ax.set_ylabel('Ic [mA]')

    # 4. Charakterystyka ZWROTNA: Ube = f(Uce) dla Ib = const
    figure()
    fig, ax = plt.subplots()
    for j in range(0, noOfCurves):
        plt.plot(setValues, measValues_2[j, :], marker='d',
                 label=f'Ib = {parameterValues[j] * 1000} uA')
    ax.grid()
    ax.legend()
    ax.set_title('4. Charakterystyki Zwrotne')
    ax.set_xlabel('Uce [V]')
    ax.set_ylabel('Ube [V]')

    # Pokaż wszystkie wykresy
    plt.show()

finally:
    if ser and ser.is_open:
        # Upewnij się, że port jest resetowany przed zamknięciem
        ser.write(b'CURR 0.0001\n')
        ser.readline()
        ser.write(b'VOLT2 0.000\n')
        ser.readline()
        ser.close()
        print('Port closed')
    else:
        print(
            '------------------------------  vvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvv ------------------------')
        print(
            '------------------------------- Port not opened: check serial port name (e.g. COM6) or if it is used by another application! ------------------------')

    if csv_file and not csv_file.closed:
        csv_file.close()
        print('File closed')
    else:
        if ser and ser.is_open:  # Sprawdź, czy problemem nie był port
            print(
                '---------------------- File not opened: check permissions or if it is used by another application! -------------------------------')