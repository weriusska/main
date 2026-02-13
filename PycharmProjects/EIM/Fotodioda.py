import numpy as np
import serial
import time

import matplotlib
import matplotlib.pyplot as plt

from pylab import *


# ser.write(b'VOLT1 3.141\n')       #ustawienie napięcia SEM1 w [V]
# ser.write(b'VOLT2 6.284\n')       #ustawienie napięcia SEM2 w [V]
# ser.write(b'CURR 2.721\n')        #ustawienie prądu SPM w [mA]
# ser.write(b'MEAS:CURR? (@2)\n')   #pomiar prądu w kan. 2, czyli SEM2
# ser.write(b'MEAS:VOLT? (@3)\n')   #pomiar napięcia w kan. 3, czyli na SPM
# ser.write(b'MEAS:VOLT? (@4)\n')   #pomiar napięcia w kan. 4, czyli wej AUX
# ser.write(b'MEAS:CURR? (@1)\n')   #pomiar prądu w kan. 1, czyli SEM1

#   pomiar ch-ki diody lub innego elementu 2 końcówkowego
#
#   SPM -> A/K
#   gnd -> K/A
#

def getMeasValue(n_max, t_delay, order, prec):
    # zwraca odczytaną wartoć, czekając aż odczyt się ustabilizuje
    # n - timeout
    _startTime = time.time()
    _n = 0
    _meas = 0
    _pMeas = 0;
    while _n < n_max:
        time.sleep(t_delay)

        ser.write(order)
        _line = ser.readline()
        _pMeas = _meas
        _meas = float(_line)

        print("    --- n = " + str(_n) + " meas = " + str(_meas))

        # if( np.abs( _pMeas - _meas ) < np.abs( _meas ) * prec ):
        if (np.abs(_pMeas - _meas) < prec):
            print('  --prec achieved\n')
            break
        _n = _n + 1
    if _n == n_max:
        print('  --timeout achieved\n')
    _endTime = time.time()
    print("  --time elpsed = %s" % (_endTime - _startTime))
    return _meas


try:
    print('trying to open port')
    ser = serial.Serial('COM4', 115200)
    print('port opened')
    print('trying to create file')
    csv_file = open("measurements.csv", "w")
    print('file opened')

    setValues = [-50, -20, -10, -5, -2, -1, -0.5, -0.2, -0.1, -0.05, -0.02, -0.01, -0.005, -0.002, -0.001,
                 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50]

    size = np.size(setValues)

    measValues = np.zeros((size, 1), dtype=float)

    print('Starting measurements')
    csv_file.write('Ud [V], Id [mA]\n')

    for i in range(0, size):
        # setValues[i] = cur
        cur = setValues[i]
        order = 'CURR ' + str(cur) + '\n'
        ser.write(bytes(order, 'utf-8'))
        line1 = ser.readline()

        time.sleep(1)
        meas = getMeasValue(40, 0.1, b'MEAS:VOLT? (@3)\n', 0.0001)
        measValues[i] = meas

        print('For I=' + str(setValues[i]) + ' mA Ud=' + str(meas) + ' V')
        csv_file.write(str(meas) + ',' + str(setValues[i]) + '\n')

    ser.write(b'CURR 0.0001\n')
    line1 = ser.readline()

    figure()
    fig, ax = plt.subplots()
    plt.plot(measValues, setValues, label='zener')
    ax.grid()
    ax.legend()
    ax.set_xlabel('Ud [V]')  # nazwa osi X
    ax.set_ylabel('Id [mA]')  # nazwa osi Y
    ax.axis([-10.0, 1, -50.0, 50.0])  # zakresy osi

    ax.xaxis.set_major_locator(MultipleLocator(1))


    def major_tick(x, pos):
        # format minor tic label
        return "%.0f" % (x / 1E9)


    # ax.xaxis.set_major_formatter( FuncFormatter(major_tick) )

    plt.show()

finally:
    ser.close()
    print('port closed')
    csv_file.close()
    print('file closed')
