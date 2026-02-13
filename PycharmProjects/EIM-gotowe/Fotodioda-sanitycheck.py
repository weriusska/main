import serial
import time

# --- Ustawienia ---
PORT_COM = 'COM6'  # Proszę ustawić poprawny port (np. 'COM6')
BAUDRATE = 115200

# --- Ustawienia Testu ---
# Napięcie polaryzacji wstecznej fotodiody
UD_TEST_V = 10.0
# Prąd testowy do włączenia diody LED [cite: 797]
IF_LED_TEST_MA = 10.0

# --- Oczekiwane zakresy ---
# Prąd ciemny powinien być bardzo mały (np. < 10 uA)
IDR_DARK_EXPECTED_MAX_MA = 0.01
# Prąd foto musi być znacząco ujemny (np. < -0.1 mA)
IDR_LIGHT_EXPECTED_MIN_MA = -0.1

ser = None
print("--- Skrypt Diagnostyczny Testera (dla Fotodiody) ---")
print(f"Konfiguracja: Port={PORT_COM}, Baudrate={BAUDRATE}")

try:
    ser = serial.Serial(PORT_COM, BAUDRATE, timeout=1.0)
    print(f"Port {PORT_COM} otwarty pomyślnie.")

    print("\nProszę zweryfikować fizyczne podłączenie (wg. str. 20):")
    print("  SPM (@3) -> Anoda Diody LED")
    print("  GND      -> Katoda Diody LED")
    print("  SEM2 (@2) -> Katoda Fotodiody")
    print("  GND      -> Anoda Fotodiody")
    input("\nNaciśnij ENTER, aby rozpocząć test...")

    # --- Krok 1: Ustawienie napięcia polaryzacji fotodiody ---
    print(f"\nUstawianie napięcia fotodiody Ud = {UD_TEST_V} V (na SEM2 @2)")
    order_ud = f'VOLT2 {UD_TEST_V}\n'  # [cite: 103]
    ser.write(bytes(order_ud, 'utf-8'))
    ser.readline()  # Odczyt potwierdzenia
    time.sleep(1.0)

    # --- Krok 2: Test prądu CIEMNEGO ---
    print(f"Test prądu ciemnego (If_led = 0 mA na SPM @3)")
    order_if_off = f'CURR 0.0\n'  #
    ser.write(bytes(order_if_off, 'utf-8'))
    ser.readline()
    time.sleep(1.0)  # Stabilizacja

    # Pomiar prądu fotodiody Idr
    ser.write(b'MEAS:CURR? (@2)\n')
    line_id_dark = ser.readline().decode().strip()
    meas_Idr_dark = float(line_id_dark)

    # --- Krok 3: Test prądu FOTO ---
    print(f"Test prądu foto (If_led = {IF_LED_TEST_MA} mA na SPM @3)")
    order_if_on = f'CURR {IF_LED_TEST_MA}\n'  #
    ser.write(bytes(order_if_on, 'utf-8'))
    ser.readline()
    time.sleep(1.0)  # Stabilizacja

    # Pomiar prądu fotodiody Idr
    ser.write(b'MEAS:CURR? (@2)\n')
    line_id_light = ser.readline().decode().strip()
    meas_Idr_light = float(line_id_light)

    # --- Krok 4: Analiza i Werdykt ---
    print("\n--- WYNIKI TESTU DIAGNOSTYCZNEGO ---")

    # Sprawdzenie prądu ciemnego
    print(f"\n[Test Prądu Ciemnego]")
    print(f"  Zmierzono:   Idr_dark = {meas_Idr_dark:.6f} mA")
    print(f"  Oczekiwano:  |Idr_dark| < {IDR_DARK_EXPECTED_MAX_MA} mA")
    if abs(meas_Idr_dark) < IDR_DARK_EXPECTED_MAX_MA:
        print("  WERDYKT: Poprawnie! Prąd ciemny jest znikomy.")
    else:
        print(f"  WERDYKT: BŁĄD! Prąd ciemny ({meas_Idr_dark:.6f} mA) jest za duży.")
        print("     -> Możliwe przyczyny: Błąd pomiaru, uszkodzona fotodioda, światło z otoczenia.")

    # Sprawdzenie prądu foto
    print(f"\n[Test Prądu Foto]")
    print(f"  Zmierzono:   Idr_light = {meas_Idr_light:.6f} mA")
    print(f"  Oczekiwano:  Idr_light < {IDR_LIGHT_EXPECTED_MIN_MA} mA (znacząco ujemny)")

    is_responsive = meas_Idr_light < (
                meas_Idr_dark - abs(IDR_LIGHT_EXPECTED_MIN_MA))  # Musi być mniejszy niż prąd ciemny

    if is_responsive:
        print("  WERDYKT: Poprawnie! Fotodioda reaguje na światło LED.")
        print("     -> Układ jest gotowy do pomiaru charakterystyk.")
    else:
        print(f"  WERDYKT: BŁĄD! Fotodioda nie reaguje poprawnie na światło.")
        print("     -> Sprawdź podłączenie LED, podłączenie fotodiody i ich polaryzację.")

finally:
    if ser and ser.is_open:
        # Bezpieczne resetowanie przyrządów
        print("\nResetowanie testera do stanu bezpiecznego (Ud=0V, If=0mA)...")
        ser.write(b'CURR 0.0\n')  #
        ser.readline()
        ser.write(b'VOLT2 0.0\n')  # [cite: 103]
        ser.readline()
        ser.close()
        print(f"Port {PORT_COM} zamknięty.")
    else:
        print(f"\n BŁĄD KRYTYCZNY: Nie można otworzyć portu {PORT_COM}.")