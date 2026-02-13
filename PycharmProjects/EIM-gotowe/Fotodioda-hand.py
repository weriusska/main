import serial
import time

# *** ZMIEŃ 'COM6' NA SWÓJ PORT *** [cite: 19, 21]
PORT_COM = 'COM6'
BAUDRATE = 115200

ser = None
try:
    ser = serial.Serial(PORT_COM, BAUDRATE, timeout=1.0)
    print(f"Port {PORT_COM} otwarty.")

    time.sleep(1.0)

    # --- Krok 1: Ustaw prąd LED (parametr) ---
    # Ustawiamy If_led = 10.0 mA na SPM [cite: 105]
    ser.write(b'CURR 10.0\n')
    ser.readline()  # Odczytaj echo/potwierdzenie z testera

    # --- Krok 2: Ustaw napięcie fotodiody (oś X) ---
    # Ustawiamy Ud = 10.0 V na SEM2 [cite: 103]
    ser.write(b'VOLT2 10.0\n')
    ser.readline()  # Odczytaj echo/potwierdzenie

    # --- Krok 3: Zmierz prąd fotodiody (wynik) ---
    # Pytamy o prąd Idr na SEM2 [cite: 104]
    ser.write(b'MEAS:CURR? (@2)\n')

    # Odczytaj odpowiedź
    wynik_linia = ser.readline()
    wynik_str = wynik_linia.decode().strip()

    print(f"\n--- ZMIERZONY WYNIK ---")
    print(f"  Odpowiedź z testera: {wynik_str}")
    print(f"  (Ustawiono If_led=10.0 mA, Ud=10.0 V)")

except Exception as e:
    print(f"Wystąpił błąd: {e}")

finally:
    if ser and ser.is_open:
        # --- Krok 4: Bezpieczne resetowanie ---
        print("\nResetowanie testera (0mA, 0V)...")
        ser.write(b'CURR 0.0\n')
        ser.readline()
        ser.write(b'VOLT2 0.0\n')
        ser.readline()

        ser.close()
        print("Port zamknięty.")
    else:
        print(f"BŁĄD: Nie można było otworzyć portu {PORT_COM}.")