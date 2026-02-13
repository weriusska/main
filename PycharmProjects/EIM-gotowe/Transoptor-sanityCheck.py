import serial
import time

# --- Ustawienia ---
PORT_COM = 'COM9'  # Proszę ustawić poprawny port (np. 'COM6')
BAUDRATE = 115200

# === Punkt pracy do testu ===
UCE_TEST_V = 5.0  # Stałe napięcie na wyjściu (fototranzystorze)
ID_TEST_MA = 5.0  # Prąd testowy "włączający" diodę LED

# Oczekiwane zakresy
IC_DARK_MAX_MA = 0.01  # Prąd "ciemny" (gdy LED nie świeci)
IC_LIGHT_MIN_MA = 0.5  # Prąd "jasny" (musi być znacznie większy)

ser = None
print("--- Skrypt Diagnostyczny Testera (dla Transoptora) ---")
print(f"Konfiguracja: Port={PORT_COM}, Baudrate={BAUDRATE}")

try:
    ser = serial.Serial(PORT_COM, BAUDRATE, timeout=1.0)
    print(f" Port {PORT_COM} otwarty pomyślnie.")

    print("\nProszę zweryfikować fizyczne podłączenie Transoptora:")
    print("  WEJŚCIE (LED):")
    print("    SPM (@3) -> Anoda Diody (+)")
    print("    GND -> Katoda Diody (-)")
    print("  WYJŚCIE (Fototranzystor):")
    print("    SEM2 (@2) -> Kolektor (C)")
    print("    GND -> Emiter (E)")
    input("\nNaciśnij ENTER, aby rozpocząć test...")

    # --- Krok 1: Ustawienie obwodu wyjściowego ---
    print(f"\nUstawianie napięcia na wyjściu: Uce = {UCE_TEST_V} V")
    order_uce = f'VOLT2 {UCE_TEST_V}\n'
    ser.write(bytes(order_uce, 'utf-8'))
    ser.readline()

    # --- Krok 2: Pomiar prądu "ciemnego" (Test A) ---
    print("Test A: Mierzenie prądu ciemnego (LED wyłączona)...")
    ser.write(b'CURR 0.0\n')  # Ustaw Id = 0 mA
    ser.readline()
    time.sleep(1.0)

    ser.write(b'MEAS:CURR? (@2)\n')  # Zmierz prąd wyjściowy Ic
    line_ic_dark = ser.readline()
    meas_Ic_dark = float(line_ic_dark)

    # --- Krok 3: Pomiar prądu "jasnego" (Test B) ---
    print(f"Test B: Mierzenie prądu 'jasnego' (LED włączona na {ID_TEST_MA} mA)...")
    order_id = f'CURR {ID_TEST_MA}\n'
    ser.write(bytes(order_id, 'utf-8'))  # Ustaw Id = 5 mA
    ser.readline()
    time.sleep(1.0)

    ser.write(b'MEAS:CURR? (@2)\n')  # Zmierz prąd wyjściowy Ic
    line_ic_light = ser.readline()
    meas_Ic_light = float(line_ic_light)

    # Pomiar napięcia na diodzie (Uf)
    ser.write(b'MEAS:VOLT? (@3)\n')
    line_uf = ser.readline()
    meas_Uf = float(line_uf)

    # --- Krok 4: Analiza i Werdykt ---
    print("\n--- WYNIKI TESTU DIAGNOSTYCZNEGO ---")

    print(f"\n[Test Napięcia Wejściowego (Uf)]")
    print(f"  Zmierzono:   Uf = {meas_Uf:.4f} V (przy Id={ID_TEST_MA} mA)")
    print(f"  Oczekiwano:  ~1.0 V - 1.5 V (typowo dla diody LED)")
    if 0.8 < meas_Uf < 2.0:
        print("  WERDYKT: Poprawnie! Dioda LED na wejściu działa.")
    else:
        print("  WERDYKT: BŁĄD! Złe napięcie na diodzie. Sprawdź polaryzację wejścia.")

    print(f"\n[Test Przekładni (CTR)]")
    print(f"  Prąd ciemny (Ic_dark):   {meas_Ic_dark:.4f} mA")
    print(f"  Prąd jasny (Ic_light):  {meas_Ic_light:.4f} mA")

    if meas_Ic_light > IC_LIGHT_MIN_MA and meas_Ic_light > meas_Ic_dark * 5:
        ctr = (meas_Ic_light / ID_TEST_MA) * 100
        print(f"  WERDYKT: Poprawnie! Transoptor działa.")
        print(f"     -> Przekładnia prądowa (CTR) w tym punkcie wynosi ok. {ctr:.1f} %.")
    else:
        print("  WERDYKT: BŁĄD! Brak reakcji na wyjściu.")
        print("     -> Sprawdź okablowanie obwodu wyjściowego lub polaryzację diody LED.")


finally:
    if ser and ser.is_open:
        # Bezpieczne resetowanie przyrządów
        print("\nResetowanie testera do stanu bezpiecznego (0V, 0A)...")
        ser.write(b'CURR 0.0\n')
        ser.readline()
        ser.write(b'VOLT2 0.0\n')
        ser.readline()
        ser.close()
        print(f"Port {PORT_COM} zamknięty.")
    else:
        print(f"\n BŁĄD KRYTYCZNY: Nie można otworzyć portu {PORT_COM}.")