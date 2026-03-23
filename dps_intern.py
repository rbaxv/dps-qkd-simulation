import math
import random
import numpy as np

# Constants
PHASES = list(range(0, 361, 10))  # 0° to 360° in 10° steps
N_TRIALS = 1000
DETECTOR_THRESHOLD = 1  # Minimum number of photons to detect

# Phase object
class Phase:
    def _init_(self, phase_id=None, time=0.0, photon=0):
        self.time = time
        self.photon = photon
        self.id = phase_id if photon >= DETECTOR_THRESHOLD else None

    def _repr_(self):
        return f"Phase(id={self.id}, time={self.time:.2f}, photon={self.photon})"

# Pulse object
class Pulse:
    def _init_(self, phase: Phase):
        self.phase = phase

    def has_photon(self):
        return self.phase.photon >= DETECTOR_THRESHOLD and self.phase.id is not None

    def get_phase_radians(self):
        return math.radians(self.phase.id) if self.phase.id is not None else None

    def _repr_(self):
        return f"Pulse({self.phase})"

# Mach-Zehnder Interferometer simulation
class MachZehnderInterferometer:
    def interfere(self, pulse1: Pulse, pulse2: Pulse):
        if not (pulse1.has_photon() and pulse2.has_photon()):
            return {
                'port_0': 0.5,
                'port_1': 0.5,
                'note': 'Not counted for visibility'
            }

        phi1 = pulse1.get_phase_radians()
        phi2 = pulse2.get_phase_radians()
        delta_phi = phi2 - phi1

        port_0 = 0.5 * (1 + math.cos(delta_phi))
        port_1 = 1.0 - port_0

        return {
            'port_0': round(port_0, 4),
            'port_1': round(port_1, 4),
            'delta_phi_deg': round(math.degrees(delta_phi), 1),
            'note': 'Counted for visibility'
        }

# Generate individual pulse
def generate_pulse(mean_photon_number):
    photon_count = np.random.poisson(mean_photon_number)
    phase_id = random.choice(PHASES) if photon_count >= DETECTOR_THRESHOLD else None
    return Pulse(Phase(phase_id=phase_id, photon=photon_count))

# Simulate pulse pair (both from same pulse type)
def simulate_random_pair():
    mean_photon = 0.9
    return generate_pulse(mean_photon), generate_pulse(mean_photon)

# Run the experiment and calculate visibility
def calculate_visibility_from_trials():
    mzi = MachZehnderInterferometer()
    contrasts = []
    total_trials = 0
    counted_trials = 0

    print("\n--- Mach-Zehnder Interference Simulation ---\n")
    for i in range(N_TRIALS):
        p1, p2 = simulate_random_pair()
        result = mzi.interfere(p1, p2)
        contrast = abs(result['port_0'] - result['port_1'])

        print(f"Trial {i+1:02}:")
        print(f"  Pulse 1: {p1}")
        print(f"  Pulse 2: {p2}")
        print(f"  Port 0: {result['port_0']:.3f}, Port 1: {result['port_1']:.3f}")
        print(f"  Contrast: {contrast:.4f}, Note: {result['note']}\n")

        total_trials += 1
        if result['note'] == 'Counted for visibility':
            contrasts.append(contrast)
            counted_trials += 1

    if counted_trials == 0:
        print(" No valid interference trials detected. Cannot calculate visibility.")
        return

    I_max = max(contrasts)
    I_min = min(contrasts)
    visibility = (I_max - I_min) / (I_max + I_min)

    print(" Final Visibility Results:")
    print(f"  Valid Trials: {counted_trials}")
    print(f"  Total Trials: {total_trials}")
    print(f"  I_max: {I_max:.4f}, I_min: {I_min:.4f}")
    print(f"   Visibility: {round(visibility, 4)}")

# Run the code
if _name_ == "_main_":
    calculate_visibility_from_trials()