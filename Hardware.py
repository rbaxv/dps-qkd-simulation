import random
import math

class OpticalChannel:
    def __init__(self, distance_km, attenuation_db_per_km=0.2):
        self.distance_km = distance_km
        self.attenuation_db_per_km = attenuation_db_per_km
        self.survival_probability = 10**(-(self.distance_km * self.attenuation_db_per_km) / 10)

    def transmit_pulse(self, photon_count):
        received_photons = 0
        for _ in range(photon_count):
            if random.random() < self.survival_probability:
                received_photons += 1
        return received_photons

class MachZehnderInterferometer:

    # Add phase_noise_std_dev to the constructor with a default value
    def __init__(self, ideal_split_ratio=0.5, phase_noise_std_dev=0.0):
        self.ideal_split_ratio = ideal_split_ratio
        # This parameter controls the amount of random phase fluctuation
        self.phase_noise_std_dev = phase_noise_std_dev 
        # print(f"DEBUG MZI: Initialized with phase_noise_std_dev = {self.phase_noise_std_dev}") # ADD THIS


    def interfere_pulses(self, phase_n_minus_1, phase_n):
        delta_phi = (phase_n - phase_n_minus_1) % (2 * math.pi)

        if delta_phi > math.pi:
            delta_phi -= 2 * math.pi
        elif delta_phi < -math.pi:
            delta_phi += 2 * math.pi


        phase_noise = random.gauss(0, self.phase_noise_std_dev)
        delta_phi_noisy = delta_phi + phase_noise


        prob_dm1 = math.cos(delta_phi_noisy / 2)**2
        prob_dm2 = math.sin(delta_phi_noisy / 2)**2


        total_prob = prob_dm1 + prob_dm2
        if total_prob > 0: # Avoid division by zero if both are zero
            prob_dm1 /= total_prob
            prob_dm2 /= total_prob
        
        return prob_dm1, prob_dm2
    
class SinglePhotonDetector:
    def __init__(self, quantum_efficiency=0.9, dark_count_rate_per_ns=1e-7, time_window_ns=1):
        self.quantum_efficiency = quantum_efficiency 
        self.dark_count_rate = dark_count_rate_per_ns
        self.time_window = time_window_ns 
        
        self.prob_dark_count_per_window = self.dark_count_rate * self.time_window
        # print(f"DEBUG SPD: Initialized with quantum_efficiency={self.quantum_efficiency}, dark_count_rate_per_ns={self.dark_count_rate}, prob_dark_count_per_window={self.prob_dark_count_per_window}") # ADD THIS


    def detect(self, incident_photons):
        click = False
        
        if incident_photons > 0:
            prob_actual_detection = 1 - (1 - self.quantum_efficiency)**incident_photons
            if random.random() < prob_actual_detection:
                click = True
        
        if not click: 
             if random.random() < self.prob_dark_count_per_window:
                 click = True
                 
        return click 

class Receiver:
    
    def __init__(self, detector_efficiency=0.9, dark_count_rate=1e-7, phase_noise_std_dev = 0.0):
        self.mzi = MachZehnderInterferometer(phase_noise_std_dev=phase_noise_std_dev)
        self.detector_dm1 = SinglePhotonDetector(detector_efficiency, dark_count_rate)
        self.detector_dm2 = SinglePhotonDetector(detector_efficiency, dark_count_rate)
        self.raw_clicks_info = [] 
        self.bob_raw_key_bits = [] 
        # print(f"DEBUG Receiver: Initialized with detector_efficiency={detector_efficiency}, dark_count_rate={dark_count_rate}, phase_noise_std_dev={phase_noise_std_dev}") # ADD THIS
        
# In dps_qkd_hardware.py, inside the Receiver class

    def receive_and_measure(self, time_slot, current_pulse_photons, current_pulse_phase,
                            previous_pulse_photons, previous_pulse_phase):

        prob_dm1_ideal, prob_dm2_ideal = self.mzi.interfere_pulses(
            previous_pulse_phase, current_pulse_phase
        )


        incident_photons_dm1_signal = 0
        incident_photons_dm2_signal = 0


        if previous_pulse_photons > 0 and current_pulse_photons > 0:
            effective_incoming_photons = min(current_pulse_photons, previous_pulse_photons)
            # Distribute these effective photons based on the ideal interference probabilities
            incident_photons_dm1_signal = round(effective_incoming_photons * prob_dm1_ideal)
            incident_photons_dm2_signal = round(effective_incoming_photons * prob_dm2_ideal)


        click_dm1 = self.detector_dm1.detect(incident_photons_dm1_signal)
        click_dm2 = self.detector_dm2.detect(incident_photons_dm2_signal)



        measured_phase_diff = None
        bob_bit = None

        if click_dm1 and not click_dm2:
            measured_phase_diff = 0.0
            bob_bit = 0
        elif click_dm2 and not click_dm1:
            measured_phase_diff = math.pi
            bob_bit = 1
        elif click_dm1 and click_dm2:
            
            if prob_dm1_ideal > prob_dm2_ideal:
                measured_phase_diff = 0.0
                bob_bit = 0
            else:
                measured_phase_diff = math.pi
                bob_bit = 1
           
        else: # No clicks at all
            measured_phase_diff = None
            bob_bit = None

        self.raw_clicks_info.append({
            'time_slot': time_slot,
            'click_dm1': click_dm1,
            'click_dm2': click_dm2,
            'measured_phase_diff': measured_phase_diff,
            'bob_inferred_bit': bob_bit
        })

        return click_dm1, click_dm2, measured_phase_diff, bob_bit