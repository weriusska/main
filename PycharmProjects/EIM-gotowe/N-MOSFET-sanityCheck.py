import serial
import time

# --- Ustawienia ---
PORT_COM = 'COM9'  # Proszę ustawić poprawny port (np. 'COM6')
BAUDRATE = 115200

# Punkt pracy do testu (Q-point)
UGS_TEST_V = 3.0  # Napięcie włączenia (powyżej Uth)
UDS_TEST_V = 5.0  # Napięcie w obszarze nasycenia

# Oczekiwane zakresy
ID_EXPECTED_MIN_MA = 0.1  # Prąd musi być dodatni i mierzalny
IG_EXPECTED_MAX_MA = 0.001  # Prąd bramki musi być bliski zera (1 uA)

ser = None
print("--- Skrypt Diagnostyczny Testera (dla N-MOSFET) ---")
print(f"Konfiguracja: Port={PORT_COM}, Baudrate={BAUDRATE}")

try:
    ser = serial.Serial(PORT_COM, BAUDRATE, timeout=1.0)
    print(f"Port {PORT_COM} otwarty pomyślnie.")

    print("\nProszę zweryfikować fizyczne podłączenie N-MOSFET:")
    print("  SEM1 (@1) -> Bramka (G)")
    print("  SEM2 (@2) -> Dren (D)")
    print("  GND -> Źródło (S)")
    input("\nNaciśnij ENTER, aby rozpocząć test...")

    # --- Krok 1: Ustawienie punktu pracy ---
    print(f"\nUstawianie punktu pracy: Ugs = {UGS_TEST_V} V, Uds = {UDS_TEST_V} V")

    # Ustaw napięcie bramki (na SEM1 @1)
    order_ugs = f'VOLT1 {UGS_TEST_V}\n'
    ser.write(bytes(order_ugs, 'utf-8'))
    ser.readline()  # Odczyt potwierdzenia

    # Ustaw napięcie drenu (na SEM2 @2)
    order_uds = f'VOLT2 {UDS_TEST_V}\n'
    ser.write(bytes(order_uds, 'utf-8'))
    ser.readline()  # Odczyt potwierdzenia

    print("Punkt pracy ustawiony. Stabilizacja (1 sekunda)...")
    time.sleep(1.0)

    # --- Krok 2: Pomiar wyników ---
    print("Wykonywanie pomiarów...")

    # Pomiar prądu drenu Id (na SEM2 @2)
    ser.write(b'MEAS:CURR? (@2)\n')
    line_id = ser.readline()
    meas_Id = float(line_id)

    # Pomiar prądu bramki Ig (na SEM1 @1)
    ser.write(b'MEAS:CURR? (@1)\n')
    line_ig = ser.readline()
    meas_Ig = float(line_ig)

    # --- Krok 3: Analiza i Werdykt ---
    print("\n--- WYNIKI TESTU DIAGNOSTYCZNEGO ---")

    # Sprawdzenie Prądu Drenu Id (BŁĄD LOGIKI KODU)
    print(f"\n[Test Prądu Drenu (Id)]")
    print(f"  Zmierzono:   Id = {meas_Id:.4f} mA")
    print(f"  Oczekiwano:  Id > {ID_EXPECTED_MIN_MA} mA (dodatni)")
    if meas_Id > ID_EXPECTED_MIN_MA:
        print("  WERDYKT: Poprawnie! Prąd drenu jest dodatni.")
        print("     -> Wygląda na to, że błąd z 'minus Id' został naprawiony.")
    else:
        print("  WERDYKT: BŁĄD! Prąd drenu jest ujemny lub zerowy.")


    # Sprawdzenie Prądu Bramki Ig (BŁĄD OKABLOWANIA / ELEMENTU)
    print(f"\n[Test Prądu Bramki (Ig)]")
    print(f"  Zmierzono:   Ig = {meas_Ig:.6f} mA")  # Większa precyzja
    print(f"  Oczekiwano:  |Ig| < {IG_EXPECTED_MAX_MA} mA (bliski zera)")

    if abs(meas_Ig) < IG_EXPECTED_MAX_MA:
        print("  WERDYKT: Poprawnie! Prąd bramki jest znikomy.")
        print("     -> Układ jest poprawnie podłączony do bramki MOSFET.")
    else:
        print("  WERDYKT: BŁĄD! Zmierzony prąd bramki jest za duży.")
        print("     -> Prawdopodobna przyczyna: Uszkodzona bramka tranzystora lub błąd okablowania.")


finally:
    if ser and ser.is_open:
        # Bezpieczne resetowanie przyrządów
        print("\nResetowanie testera do stanu bezpiecznego (0V, 0V)...")
        ser.write(b'VOLT1 0.0\n')
        ser.readline()
        ser.write(b'VOLT2 0.0\n')
        ser.readline()
        ser.close()
        print(f"Port {PORT_COM} zamknięty.")
    else:
        print(f"\n BŁĄD KRYTYCZNY: Nie można otworzyć portu {PORT_COM}.")