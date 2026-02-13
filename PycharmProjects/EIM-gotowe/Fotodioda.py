import numpy as np
import serial
import time
import matplotlib
import matplotlib.pyplot as plt
from pylab import *


#   Schemat podłączenia FOTODIODY (wg. str. 20):
#
#   --- Dioda LED (oświetlacz) ---
#   SPM (@3) -> Anoda Diody LED
#   GND      -> Katoda Diody LED
#
#   --- Fotodioda (mierzona) ---
#   SEM2 (@2) -> Katoda Fotodiody
#   GND       -> Anoda Fotodiody
#

def getMeasValue(ser_port, n_max, t_delay, order, prec):
    """
    Zwraca odczytaną wartość, czekając aż odczyt się ustabilizuje.
    (Funkcja z drobną poprawką .decode() )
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
            _meas = float(_line.decode().strip())
        except ValueError:
            # Poprawka: .decode() jest funkcją
            print(f"Błąd konwersji: odebrano '{_line}', próba ponowna.")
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

    print('Trying to create file fotodioda_measurements.csv...')
    csv_file = open("fotodioda_measurements.csv", "w")
    print('File opened')

    # === USTAWIENIA POMIARU ===

    # Parametr (PRĄD DIODY LED If_led) [mA]
    # [źródło: 797]
    # (*** DOSTOSUJ TE WARTOŚCI *** na podstawie ręcznych pomiarów [źródło: 789-790])
    parameterValues = [30, 40, 50]

    # Oś X (NAPIĘCIE FOTODIODY Ud) [V]
    # [źródło: 804] - Mierzymy od polaryzacji wstecznej (zaporowej) do lekkiej polaryzacji przewodzenia
    setValues = [-9,-8,-7,-6,-5,-4,-3,-2,-1,0,0.3, 0.34, 0.39, 0.44, 0.50]

    noOfCurves = np.size(parameterValues)
    noOfPoints = np.size(setValues)

    # measValues przechowuje prąd fotodiody Idr [mA]
    # [źródło: 795]
    measValues = np.zeros((noOfCurves, noOfPoints), dtype=float)

    print('--- Starting measurements ---')

    for j in range(0, noOfCurves):
        If_led = parameterValues[j]
        # Używamy SPM (@3) jako źródła prądowego
        order = f'CURR {If_led}\n'
        ser.write(bytes(order, 'utf-8'))
        ser.readline()
        print(f'-------------\n Ustawiono If_led = {If_led} mA \n')
        time.sleep(2)  # Czas na stabilizację LED

        for i in range(0, noOfPoints):
            Ud = setValues[i]
            # SEM2 (@2) ustawia napięcie fotodiody
            order = f'VOLT2 {Ud}\n'
            ser.write(bytes(order, 'utf-8'))
            ser.readline()
            time.sleep(1)

            # Mierzymy prąd fotodiody Idr na module SEM2 (@2)
            # [źródło: 104]
            meas_Idr = getMeasValue(ser, 40, 0.2, b'MEAS:CURR? (@2)\n', 0.0001)

            measValues[j, i] = -meas_Idr

            print(f'  Dla Ud={Ud} V: Idr={meas_Idr} mA')



    print('--- Measurements finished ---')

    # Resetowanie OBU kanałów (SPM na prąd 0, SEM2 na napięcie 0)
    ser.write(b'CURR 0.0\n')  # Reset SPM
    ser.readline()
    ser.write(b'VOLT2 0.0\n')  # Reset SEM2
    ser.readline()

    # === ZAPIS DO PLIKU CSV ===
    print('Writing data to fotodioda_measurements.csv ...')
    csv_file.write('If_led_set_mA,Ud_set_V,Idr_meas_mA\n')
    for j in range(noOfCurves):
        for i in range(noOfPoints):
            csv_file.write(f'{parameterValues[j]},{setValues[i]},{measValues[j, i]}\n')
    print('Data written to CSV.')

    # === RYSOWANIE WYKRESÓW ===
    # Wymagana jest jedna rodzina charakterystyk: Idr = f(Ud)

    fig, ax = plt.subplots()
    for j in range(0, noOfCurves):
        plt.plot(setValues, measValues[j, :], marker='x',
                 label=f'If_led = {parameterValues[j]} mA')
    ax.grid(True)  # Włączamy siatkę
    ax.legend()
    ax.set_title('Charakterystyki Wyjściowe Fotodiody (Idr = f(Ud))')
    ax.set_xlabel('Napięcie fotodiody Ud [V]')
    ax.set_ylabel('Prąd fotodiody Idr [mA]')

    # Ustawienie osi, aby dobrze pokazać 4. ćwiartkę 
    # (prąd ujemny przy napięciu dodatnim)
    min_curr = np.nanmin(measValues)  # Używamy nanmin, aby zignorować NaN
    max_curr = np.nanmax(measValues)

    # Zapewnijmy, że okolice zera są widoczne


    # Odwracamy oś X, aby pokazać ją rosnąco od -1.0 do 10.0
    ax.axis([setValues[-1], setValues[0], min_curr * 1.1, max_curr * 1.1])

    # Pokaż wykres
    plt.show()

finally:
    if ser and ser.is_open:
        # Upewnij się, że port jest resetowany przed zamknięciem
        ser.write(b'CURR 0.0\n')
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