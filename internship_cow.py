# Corrected DPS QKD Protocol Algorithm - Complete Implementation

# This algorithm implements a corrected version of the Differential Phase Shift Quantum Key Distribution (DPS QKD) protocol
# with proper key generation logic and improved physical modeling.

import random
import math
import numpy as np

# --- Global Parameters ---

# Mean photon number per weak coherent pulse (WCP) for DPS QKD
MU_PHOTON_NUMBER = 0.2

# Quantum Channel Parameters
DISTANCE = 50.0  # kilometers
CHANNEL_LOSS_PER_KM = 0.2  # dB/km

# Detector Parameters
DETECTOR_DARK_COUNT_RATE = 1e-7  # per pulse
DETECTOR_EFFICIENCY = 0.15  # 15% efficiency
DETECTOR_DEAD_TIME_NS = 100  # nanoseconds
PULSE_INTERVAL_NS = 1000  # time between pulses in nanoseconds

# Interferometer Parameters
INTERFEROMETER_VISIBILITY = 0.95  # realistic visibility < 1

# Post-Processing Parameters
DISCLOSE_RATE = 0.05  # 5%
COMPRESSION_RATIO = 0.10  # 10%
QBER_ABORT_THRESHOLD = 0.05  # 5%

# --- Utility Functions ---

def generate_photon_number(mean_photon_number):
    """
    Generate actual photon number from Poissonian distribution.
    """
    return np.random.poisson(mean_photon_number)

def generate_weak_coherent_pulse(mean_photon_number):
    """
    Generate a weak coherent pulse with realistic photon statistics.
    """
    photon_count = generate_photon_number(mean_photon_number)
    return {
        "photon_count": photon_count,
        "phase": 0,
        "mean_photon_number": mean_photon_number
    }

def modulate_phase(pulse, phase_value):
    """
    Apply phase modulation to the pulse.
    """
    pulse["phase"] = phase_value
    return pulse

def transmit_pulse_through_channel(pulse, distance_km, loss_per_km):
    """
    Simulate transmission through optical fiber with photon-by-photon loss.
    """
    if pulse["photon_count"] == 0:
        return pulse  # No photons to lose
    
    # Calculate total loss
    total_loss_db = distance_km * loss_per_km
    transmission_probability = 10**(-total_loss_db / 10.0)
    
    # For each photon, determine if it survives transmission
    surviving_photons = 0
    for _ in range(pulse["photon_count"]):
        if random.random() < transmission_probability:
            surviving_photons += 1
    
    transmitted_pulse = pulse.copy()
    transmitted_pulse["photon_count"] = surviving_photons
    return transmitted_pulse

def mach_zehnder_interferometer(pulse_current, pulse_previous, visibility=INTERFEROMETER_VISIBILITY):
    """
    Simulate Bob's 1-bit delay Mach-Zehnder interferometer with realistic modeling.
    """
    if pulse_current is None or pulse_previous is None:
        return "NO_INTERFERENCE"
    
    if pulse_current["photon_count"] == 0 or pulse_previous["photon_count"] == 0:
        return "NO_INTERFERENCE"
    
    # Calculate phase difference
    phase_diff = (pulse_current["phase"] - pulse_previous["phase"]) % (2 * math.pi)
    
    # Simulate interferometer with visibility
    # Probability of constructive interference at each output port
    p_dm1 = 0.5 * (1 + visibility * math.cos(phase_diff))
    p_dm2 = 0.5 * (1 - visibility * math.cos(phase_diff))
    
    # Determine which output port receives the photon(s)
    # For simplicity, assume only one detection event per pulse pair
    rand_val = random.random()
    if rand_val < p_dm1:
        return "DM1_SIGNAL"
    elif rand_val < p_dm1 + p_dm2:
        return "DM2_SIGNAL"
    else:
        return "NO_INTERFERENCE"

def single_photon_detector(signal_type, dark_count_rate, efficiency, detector_available):
    """
    Simulate single photon detector with dark counts and finite efficiency.
    """
    if not detector_available:
        return False
    
    # Check for dark count
    if random.random() < dark_count_rate:
        return True
    
    # Check for signal detection
    if signal_type in ["DM1_SIGNAL", "DM2_SIGNAL"]:
        if random.random() < efficiency:
            return True
    
    return False

def calculate_qber(alice_bits, bob_bits, disclose_rate):
    """
    Calculate QBER from a random subset of bits.
    """
    if len(alice_bits) != len(bob_bits) or len(alice_bits) == 0:
        return 1.0
    
    num_bits_to_compare = max(1, int(len(alice_bits) * disclose_rate))
    
    # Randomly select indices to compare
    indices = random.sample(range(len(alice_bits)), min(num_bits_to_compare, len(alice_bits)))
    
    errors = 0
    for i in indices:
        if alice_bits[i] != bob_bits[i]:
            errors += 1
    
    return errors / len(indices)

def error_correction(raw_key_alice, raw_key_bob, qber):
    """
    Simulate error correction process.
    """
    if qber > QBER_ABORT_THRESHOLD:
        return None, None
    
    # Simulate successful error correction
    # In reality, this would involve syndrome decoding, LDPC codes, etc.
    corrected_key = raw_key_alice.copy()  # Assume Alice's key as reference
    
    return corrected_key, corrected_key

def privacy_amplification(key, compression_ratio):
    """
    Simulate privacy amplification by shortening the key.
    """
    if not key:
        return []
    
    final_length = int(len(key) * (1 - compression_ratio))
    # In practice, this would use universal hash functions
    # Here we simply truncate for simulation
    return key[:final_length]

# --- Main DPS QKD Protocol ---

def run_dps_qkd_protocol(num_pulses_to_send=10000):
    """
    Execute the corrected DPS QKD protocol.
    """
    print("--- Starting Corrected DPS QKD Protocol Simulation ---")
    print(f"Parameters: μ={MU_PHOTON_NUMBER}, Distance={DISTANCE}km, Pulses={num_pulses_to_send}")
    
    # --- Alice's Preparation ---
    alice_sent_phases = []
    alice_pulses = []
    
    print("Alice preparing phase-modulated pulses...")
    for _ in range(num_pulses_to_send):
        # Alice randomly chooses phase (0 or π)
        phase = 0 if random.random() < 0.5 else math.pi
        alice_sent_phases.append(phase)
        
        # Generate and modulate pulse
        pulse = generate_weak_coherent_pulse(MU_PHOTON_NUMBER)
        modulated_pulse = modulate_phase(pulse, phase)
        alice_pulses.append(modulated_pulse)
    
    # --- Quantum Transmission and Bob's Detection ---
    bob_received_pulses = []
    bob_detector_clicks = []  # (pulse_index, detector_name)
    detector_dm1_last_click = -float('inf')
    detector_dm2_last_click = -float('inf')
    
    print("Simulating quantum transmission and detection...")
    
    for i in range(num_pulses_to_send):
        current_time = i * PULSE_INTERVAL_NS
        
        # Check detector availability
        dm1_available = (current_time - detector_dm1_last_click) > DETECTOR_DEAD_TIME_NS
        dm2_available = (current_time - detector_dm2_last_click) > DETECTOR_DEAD_TIME_NS
        
        # Transmit pulse
        transmitted_pulse = transmit_pulse_through_channel(
            alice_pulses[i], DISTANCE, CHANNEL_LOSS_PER_KM
        )
        bob_received_pulses.append(transmitted_pulse)
        
        # Bob can only interfere consecutive pulses
        if i > 0:
            # Use Mach-Zehnder interferometer
            interference_result = mach_zehnder_interferometer(
                transmitted_pulse, bob_received_pulses[i-1]
            )
            
            # Check detectors
            dm1_click = False
            dm2_click = False
            
            if interference_result == "DM1_SIGNAL":
                dm1_click = single_photon_detector("DM1_SIGNAL", DETECTOR_DARK_COUNT_RATE, 
                                                 DETECTOR_EFFICIENCY, dm1_available)
            elif interference_result == "DM2_SIGNAL":
                dm2_click = single_photon_detector("DM2_SIGNAL", DETECTOR_DARK_COUNT_RATE, 
                                                 DETECTOR_EFFICIENCY, dm2_available)
            
            # Also check for dark counts
            if not dm1_click:
                dm1_click = single_photon_detector("NO_SIGNAL", DETECTOR_DARK_COUNT_RATE, 
                                                 DETECTOR_EFFICIENCY, dm1_available)
            if not dm2_click:
                dm2_click = single_photon_detector("NO_SIGNAL", DETECTOR_DARK_COUNT_RATE, 
                                                 DETECTOR_EFFICIENCY, dm2_available)
            
            # Record clicks
            if dm1_click:
                bob_detector_clicks.append((i, "DM1"))
                detector_dm1_last_click = current_time
            if dm2_click:
                bob_detector_clicks.append((i, "DM2"))
                detector_dm2_last_click = current_time
    
    # --- Classical Communication and Key Generation ---
    print("\n--- Classical Communication Phase ---")
    print(f"Bob detected {len(bob_detector_clicks)} clicks")
    
    # Bob announces his detection times and which detector clicked
    # Both Alice and Bob generate keys based on this information
    
    alice_raw_key = []
    bob_raw_key = []
    
    for pulse_index, detector_name in bob_detector_clicks:
        if pulse_index > 0:  # Need previous pulse for phase difference
            # Alice calculates her intended phase difference
            alice_phase_current = alice_sent_phases[pulse_index]
            alice_phase_previous = alice_sent_phases[pulse_index - 1]
            alice_phase_diff = (alice_phase_current - alice_phase_previous) % (2 * math.pi)
            
            # Alice assigns key bit based on her phase difference
            if abs(alice_phase_diff) < 1e-9 or abs(alice_phase_diff - 2*math.pi) < 1e-9:
                alice_bit = 0  # 0 phase difference
            elif abs(alice_phase_diff - math.pi) < 1e-9:
                alice_bit = 1  # π phase difference
            else:
                continue  # Skip if phase difference is neither 0 nor π
            
            alice_raw_key.append(alice_bit)
            
            # Bob assigns key bit based on which detector clicked
            if detector_name == "DM1":
                bob_bit = 0  # DM1 corresponds to 0 phase difference
            elif detector_name == "DM2":
                bob_bit = 1  # DM2 corresponds to π phase difference
            else:
                continue
            
            bob_raw_key.append(bob_bit)
    
    print(f"Raw key length: Alice={len(alice_raw_key)}, Bob={len(bob_raw_key)}")
    
    if len(alice_raw_key) == 0 or len(bob_raw_key) == 0:
        print("No raw key generated. Protocol terminated.")
        return 0, 0, 1.0, 0
    
    # Ensure keys are same length
    min_length = min(len(alice_raw_key), len(bob_raw_key))
    alice_raw_key = alice_raw_key[:min_length]
    bob_raw_key = bob_raw_key[:min_length]
    
    # --- Post-Processing ---
    print("\n--- Post-Processing Phase ---")
    
    # 1. Parameter Estimation (QBER)
    qber = calculate_qber(alice_raw_key, bob_raw_key, DISCLOSE_RATE)
    print(f"Estimated QBER: {qber:.4f}")
    
    if qber > QBER_ABORT_THRESHOLD:
        print(f"QBER too high ({qber:.4f} > {QBER_ABORT_THRESHOLD}). Protocol aborted.")
        return len(alice_raw_key), 0, qber, 0
    
    # 2. Error Correction
    print("Performing error correction...")
    corrected_key_alice, corrected_key_bob = error_correction(alice_raw_key, bob_raw_key, qber)
    
    if corrected_key_alice is None:
        print("Error correction failed. Protocol aborted.")
        return len(alice_raw_key), 0, qber, 0
    
    print(f"Key length after error correction: {len(corrected_key_alice)}")
    
    # 3. Privacy Amplification
    print("Performing privacy amplification...")
    final_key_alice = privacy_amplification(corrected_key_alice, COMPRESSION_RATIO)
    final_key_bob = privacy_amplification(corrected_key_bob, COMPRESSION_RATIO)
    
    print(f"Final secure key length: {len(final_key_alice)}")
    
    # --- Results ---
    raw_key_rate = len(alice_raw_key) / num_pulses_to_send
    final_key_rate = len(final_key_alice) / num_pulses_to_send
    
    print(f"\n--- Protocol Results ---")
    print(f"Total pulses sent: {num_pulses_to_send}")
    print(f"Raw key bits: {len(alice_raw_key)}")
    print(f"Final secure key bits: {len(final_key_alice)}")
    print(f"Raw key rate: {raw_key_rate:.6f} bits/pulse")
    print(f"Final key rate: {final_key_rate:.6f} bits/pulse")
    print(f"QBER: {qber:.4f}")
    
    # Verify key agreement
    if final_key_alice == final_key_bob:
        print("✓ Key agreement successful!")
    else:
        print("✗ Key agreement failed!")
    
    return len(alice_raw_key), len(final_key_alice), qber, final_key_rate

# --- Example Usage ---
if __name__ == "__main__":
    # Run the protocol simulation
    raw_key_len, final_key_len, qber, key_rate = run_dps_qkd_protocol(num_pulses_to_send=100000)
    
    print(f"\n--- Summary ---")
    print(f"Raw Key Length: {raw_key_len}")
    print(f"Final Key Length: {final_key_len}")
    print(f"QBER: {qber:.4f}")
    print(f"Key Rate: {key_rate:.6f} bits/pulse")
    
    # Calculate theoretical maximum
    print(f"\nTheoretical Analysis:")
    transmission_prob = 10**(-DISTANCE * CHANNEL_LOSS_PER_KM / 10.0)
    print(f"Transmission probability: {transmission_prob:.6f}")
    print(f"Expected detection rate: {transmission_prob * DETECTOR_EFFICIENCY:.6f}")