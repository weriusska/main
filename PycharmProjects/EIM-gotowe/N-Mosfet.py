import numpy as np
import serial
import time
import matplotlib
import matplotlib.pyplot as plt
from pylab import *


#   Schemat podłączenia TRANZYSTORA UNIPOLARNEGO (N-MOSFET):
#
#   SEM1 -> Bramka (G)
#   SEM2 -> Dren (D)
#   gnd -> Źródło (S)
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

    print('Trying to create file unipolar_measurements.csv...')
    csv_file = open("unipolar_measurements.csv", "w")
    print('File opened')

    # === USTAWIENIA POMIARU ===
    # Parametr (NAPIĘCIA bramka-źródło Ugs) [V]
    # (Dostosuj te wartości do swojego tranzystora, np. na podstawie napięcia progowego)
    parameterValues = [1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2]

    # Oś X (NAPIĘCIA dren-źródło Uds) [V]
    setValues = [0.03, 0.08, 0.15, 0.3, 0.4, 0.5, 0.6, 0.75, 1, 2, 3, 5, 7, 9, 11]

    noOfCurves = np.size(parameterValues)
    noOfPoints = np.size(setValues)

    # measValues przechowuje prąd drenu Id [mA]
    measValues = np.zeros((noOfCurves, noOfPoints), dtype=float)

    print('--- Starting measurements ---')

    for j in range(0, noOfCurves):
        Ugs = parameterValues[j]
        order = f'VOLT1 {Ugs}\n'  # Używamy SEM1 jako źródła napięciowego
        ser.write(bytes(order, 'utf-8'))
        ser.readline()
        print(f'-------------\n Ustawiono Ugs = {Ugs} V \n')
        time.sleep(2)  # Czas na stabilizację

        for i in range(0, noOfPoints):
            Uds = setValues[i]
            order = f'VOLT2 {Uds}\n'  # SEM2 ustawia napięcie drenu
            ser.write(bytes(order, 'utf-8'))
            ser.readline()
            time.sleep(1)

            # Mierzymy prąd drenu Id na module SEM2
            meas_Id = getMeasValue(ser, 40, 0.2, b'MEAS:CURR? (@2)\n', 0.0001)

            measValues[j, i] = meas_Id

            print(f'  Dla Uds={Uds} V: Id={meas_Id} mA')

    print('--- Measurements finished ---')

    # Resetowanie OBU kanałów napięciowych
    ser.write(b'VOLT1 0.0\n')
    ser.readline()
    ser.write(b'VOLT2 0.0\n')
    ser.readline()

    # === ZAPIS DO PLIKU CSV ===
    print('Writing data to unipolar_measurements.csv ...')
    csv_file.write('Ugs_set_V,Uds_set_V,Id_meas_mA\n')
    for j in range(noOfCurves):
        for i in range(noOfPoints):
            csv_file.write(f'{parameterValues[j]},{setValues[i]},{measValues[j, i]}\n')
    print('Data written to CSV.')

    # === RYSOWANIE WYKRESÓW (tylko 2 wymagane) ===

    # 1. Charakterystyka WYJŚCIOWA: Id = f(Uds) dla Ugs = const
    figure()
    fig, ax = plt.subplots()
    for j in range(0, noOfCurves):
        plt.plot(setValues, measValues[j, :], marker='x',
                 label=f'Ugs = {parameterValues[j]} V')
    ax.grid()
    ax.legend()
    ax.set_title('1. Charakterystyki Wyjściowe (Unipolarny)')
    ax.set_xlabel('Uds [V]')
    ax.set_ylabel('Id [mA]')
    # Poprawka zakresu osi Y, aby poprawnie obsługiwała dodatnie wartości
    if np.max(measValues) > 0:
        ax.axis([setValues[0], setValues[-1], 0, np.max(measValues) * 1.1])
    else:
        ax.axis([setValues[0], setValues[-1], 0, 1])  # Domyślny zakres, jeśli brak prądu

    # 2. Charakterystyka PRZEJŚCIOWA: Id = f(Ugs) dla Uds = const
    figure()
    fig, ax = plt.subplots()
    for i in range(0, noOfPoints):
        # Rysujemy tylko co 3-cią krzywą, żeby nie było tłoku
        if i % 3 == 0 or i == noOfPoints - 1:
            # Oś X: cała tablica napięć Ugs (parameterValues)
            # Oś Y: kolumna 'i' z macierzy Id (measValues)
            plt.plot(parameterValues, measValues[:, i], marker='s',
                     label=f'Uds = {setValues[i]} V')
    ax.grid()
    ax.legend()
    ax.set_title('2. Charakterystyki Przejściowe (Unipolarny)')
    ax.set_xlabel('Ugs [V]')
    ax.set_ylabel('Id [mA]')

    # Pokaż oba wykresy
    plt.show()

finally:
    if ser and ser.is_open:
        # Upewnij się, że port jest resetowany przed zamknięciem
        ser.write(b'VOLT1 0.0\n')
        ser.readline()
        ser.write(b'VOLT2 0.0\n')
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