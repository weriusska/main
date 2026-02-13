import numpy as np
import serial
import time
import matplotlib
import matplotlib.pyplot as plt
from pylab import *


#   Schemat podłączenia (Transoptor, str. 21-22):
#
#   WEJŚCIE (LED):
#     SPM (@3) -> Anoda Diody (+) (pomiar Uf, sterowanie Id)
#     GND -> Katoda Diody (-)
#   WYJŚCIE (Fototranzystor):
#     SEM2 (@2) -> Kolektor (C) (pomiar Ic, sterowanie Uce)
#     GND -> Emiter (E)
#

def getMeasValue(ser_port, n_max, t_delay, order, prec):
    # (Funkcja bez zmian)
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
        if (np.abs(_pMeas - _meas) < prec):
            break
        _n = _n + 1
    if _n == n_max:
        print('  --timeout achieved\n')
    _endTime = time.time()
    return _meas


# --- Zmienne globalne ---
ser = None

try:
    print('Trying to open port COM6...')
    # *** ZMIEŃ 'COM6' NA SWÓJ PORT ***
    ser = serial.Serial('COM9', 115200, timeout=5)
    print('Port opened')

    # === USTAWIENIA POMIARU (dla Transoptora) ===

    # 1. Prądy wejściowe ID
    inputCurrents_Id = [1.0, 2.0, 3.0, 4.0, 6.0, 7.0, 8.0,
                        9.0, 10.0, 11.0, 12.0, 13.0, 14.0]

    # 2. Napięcia wyjściowe UCE
    # Wartości dla ch-ki przejściowej (jako parametr)
    outputVoltages_Uce_param = [1.0, 3.0, 6.0]

    # Wartości dla ch-ki wyjściowej (jako oś X)
    fullOutputVoltages_Uce = [ 0.08, 0.15, 0.3, 0.4, 0.5, 0.6,
                              0.75, 1, 2, 3, 5, 7, 9, 11]

    # === KONIEC USTAWIEŃ ===

    # Przygotowanie miejsca na dane
    meas_Uf = np.zeros(len(inputCurrents_Id))
    meas_Ic_transfer = np.zeros((len(outputVoltages_Uce_param), len(inputCurrents_Id)))
    meas_Ic_output = np.zeros((len(inputCurrents_Id), len(fullOutputVoltages_Uce)))

    # === POMIAR 1: Charakterystyka WEJŚCIOWA (Uf = f(Id)) ===
    print("\n--- Rozpoczynanie Pomiaru 1: Charakterystyka WEJŚCIOWA ---")
    ser.write(b'VOLT2 0.0\n')
    ser.readline()

    for i in range(len(inputCurrents_Id)):
        Id = inputCurrents_Id[i]
        order = f'CURR {Id}\n'
        ser.write(bytes(order, 'utf-8'))
        ser.readline()
        time.sleep(0.5)
        ser.write(b'MEAS:VOLT? (@3)\n')
        line = ser.readline()
        meas_Uf[i] = float(line)
        print(f'  Dla Id={Id:.1f} mA: Uf={meas_Uf[i]:.4f} V')

    # === POMIAR 2: Charakterystyka PRZEJŚCIOWA (Ic = f(Id) dla Uce=const) ===
    print("\n--- Rozpoczynanie Pomiaru 2: Charakterystyka PRZEJŚCIOWA ---")

    for j in range(len(outputVoltages_Uce_param)):
        Uce = outputVoltages_Uce_param[j]
        order = f'VOLT2 {Uce}\n'
        ser.write(bytes(order, 'utf-8'))
        ser.readline()
        print(f'-------------\n Ustawiono Uce = {Uce} V (jako parametr) \n')
        time.sleep(1.0)

        for i in range(len(inputCurrents_Id)):
            Id = inputCurrents_Id[i]
            order = f'CURR {Id}\n'
            ser.write(bytes(order, 'utf-8'))
            ser.readline()
            time.sleep(0.5)
            meas_Ic = getMeasValue(ser, 20, 0.75, b'MEAS:CURR? (@2)\n', 0.0001)
            meas_Ic_transfer[j, i] = -meas_Ic
            print(f'  Dla Id={Id:.1f} mA: Ic={meas_Ic:.4f} mA')

    # === POMIAR 3: Charakterystyka WYJŚCIOWA (Ic = f(Uce) dla Id=const) ===
    print("\n--- Rozpoczynanie Pomiaru 3: Charakterystyka WYJŚCIOWA ---")

    for j in range(len(inputCurrents_Id)):
        Id = inputCurrents_Id[j]
        order = f'CURR {Id}\n'
        ser.write(bytes(order, 'utf-8'))
        ser.readline()
        print(f'-------------\n Ustawiono Id = {Id} mA (jako parametr) \n')
        time.sleep(1.0)

        for i in range(len(fullOutputVoltages_Uce)):
            Uce = fullOutputVoltages_Uce[i]
            order = f'VOLT2 {Uce}\n'
            ser.write(bytes(order, 'utf-8'))
            ser.readline()
            time.sleep(0.5)
            meas_Ic = getMeasValue(ser, 20, 0.1, b'MEAS:CURR? (@2)\n', 0.0001)
            meas_Ic_output[j, i] = -meas_Ic
            print(f'  Dla Uce={Uce:.2f} V: Ic={meas_Ic:.4f} mA')

    print('--- Wszystkie pomiary zakończone ---')

    # Resetowanie przyrządów
    ser.write(b'CURR 0.0\n')
    ser.readline()
    ser.write(b'VOLT2 0.0\n')
    ser.readline()

    # === ZAPIS DO 3 ODDZIELNYCH PLIKÓW CSV ===

    # 1. Plik WEJŚCIOWA
    print('Zapisywanie transoptor_WEJSCIOWA.csv ...')
    with open("transoptor_WEJSCIOWA2.csv", "w") as f_in:
        f_in.write('Id_set_mA,Uf_meas_V\n')
        for i in range(len(inputCurrents_Id)):
            f_in.write(f'{inputCurrents_Id[i]},{meas_Uf[i]}\n')

    # 2. Plik PRZEJŚCIOWA
    print('Zapisywanie transoptor_PRZEJSCIOWA.csv ...')
    with open("transoptor_PRZEJSCIOWA2.csv", "w") as f_trans:
        f_trans.write('Uce_param_V,Id_set_mA,Ic_meas_mA\n')
        for j in range(len(outputVoltages_Uce_param)):
            uce_param = outputVoltages_Uce_param[j]
            for i in range(len(inputCurrents_Id)):
                id_set = inputCurrents_Id[i]
                ic_meas = meas_Ic_transfer[j, i]
                f_trans.write(f'{uce_param},{id_set},{ic_meas}\n')

    # 3. Plik WYJŚCIOWA
    print('Zapisywanie transoptor_WYJSCIOWA.csv ...')
    with open("transoptor_WYJSCIOWA2.csv", "w") as f_out:
        f_out.write('Id_param_mA,Uce_set_V,Ic_meas_mA\n')
        for j in range(len(inputCurrents_Id)):
            id_param = inputCurrents_Id[j]
            for i in range(len(fullOutputVoltages_Uce)):
                uce_set = fullOutputVoltages_Uce[i]
                ic_meas = meas_Ic_output[j, i]
                f_out.write(f'{id_param},{uce_set},{ic_meas}\n')

    print('Dane zapisane poprawnie.')

    # === RYSOWANIE 3 WYKRESÓW (bez zmian) ===
    # (ta część pozostaje taka sama jak w poprzednim skrypcie)
    figure()
    fig, ax = plt.subplots()
    plt.plot(inputCurrents_Id, meas_Uf, marker='o')
    ax.grid()
    ax.set_title('1. Charakterystyka Wejściowa Transoptora')
    ax.set_xlabel('Prąd wejściowy Id [mA]')
    ax.set_ylabel('Napięcie wejściowe Uf [V]')

    figure()
    fig, ax = plt.subplots()
    for j in range(len(outputVoltages_Uce_param)):
        plt.plot(inputCurrents_Id, meas_Ic_transfer[j, :], marker='s',
                 label=f'Uce = {outputVoltages_Uce_param[j]} V')
    ax.grid()
    ax.legend()
    ax.set_title('2. Charakterystyki Przejściowe Transoptora')
    ax.set_xlabel('Prąd wejściowy Id [mA]')
    ax.set_ylabel('Prąd wyjściowy Ic [mA]')

    figure()
    fig, ax = plt.subplots()
    for j in range(0, len(inputCurrents_Id), 2):
        plt.plot(fullOutputVoltages_Uce, meas_Ic_output[j, :], marker='x',
                 label=f'Id = {inputCurrents_Id[j]} mA')
    ax.grid()
    ax.legend()
    ax.set_title('3. Charakterystyki Wyjściowe Transoptora')
    ax.set_xlabel('Napięcie wyjściowe Uce [V]')
    ax.set_ylabel('Prąd wyjściowy Ic [mA]')

    plt.show()

finally:
    if ser and ser.is_open:
        ser.write(b'CURR 0.0\n')
        ser.readline()
        ser.write(b'VOLT2 0.0\n')
        ser.readline()
        ser.close()
        print('Port closed')
    else:
        print('------------------------------  PORT NIE ZOSTAŁ OTWARTY! ------------------------')