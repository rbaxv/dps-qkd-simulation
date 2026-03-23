from Network import Network
from HardwareConfigs import HardwareConfigs # Import the new module
import math

def calculate_qber(alice_sifted_key, bob_sifted_key):
    if len(alice_sifted_key) != len(bob_sifted_key):
        raise ValueError("Sifted keys must be of the same length to calculate QBER.")
    if not alice_sifted_key:
        return 0.0, 0
    num_errors = 0
    for i in range(len(alice_sifted_key)):
        if alice_sifted_key[i] != bob_sifted_key[i]:
            num_errors += 1
    qber = num_errors / len(alice_sifted_key)
    return qber, num_errors

def run_point_to_point_simulation(num_pulses_per_link=10000, distance_km=20,
                                  hardware_config_name=None): # Added hardware_config_name
    print("\n--- Running Point-to-Point QKD Simulation ---")

    # Load hardware configuration
    config_params = {}
    attenuation_db_per_km = HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM # Default fiber loss

    if hardware_config_name:
        config = HardwareConfigs.get_config(hardware_config_name)
        print(f"Using Hardware Configuration: {hardware_config_name} - {config.get('comment', '')}")
        config_params = {
            'avg_photon_number': config['mu'], # Renamed mu to avg_photon_number for Node constructor
            'detector_efficiency': config['detector_efficiency'],
            'dark_count_rate': config['dark_count_rate_per_ns'], # Renamed dark_count_rate_per_ns to dark_count_rate for Node constructor
            'phase_noise_std_dev': config['phase_noise_std_dev']
        }
        pulse_repetition_rate_ns_from_config = config['pulse_repetition_rate_ns']
        attenuation_db_per_km = config['attenuation_db_per_km']
    else:
        # Default parameters if no specific configuration is chosen (fallback to original common_params values)
        print("Using Default Hardware Parameters.")
        config_params = {
            'avg_photon_number': 0.2,
            'detector_efficiency': 0.9,
            'dark_count_rate': 1e-7,
            'phase_noise_std_dev': 1.5,
        }
        pulse_repetition_rate_ns_from_config = 1 # Default if no config name is given

    temp_network = Network()

    # Pass config_params directly to add_node
    node_alice = temp_network.add_node('Alice', **config_params)
    node_bob = temp_network.add_node('Bob', **config_params)

    # Pass attenuation_db_per_km to connect_nodes
    temp_network.connect_nodes('Alice', 'Bob', distance_km=distance_km,
                               attenuation_db_per_km=attenuation_db_per_km)

    print(f"Simulating point-to-point QKD for {distance_km} km with {num_pulses_per_link} pulses.")

    alice_raw_sifted_key, bob_raw_sifted_key, qber_for_link = node_alice.generate_and_share_key(
        node_bob, num_pulses_per_link, pulse_repetition_rate_ns_from_config
    )

    qber = qber_for_link
    num_errors = int(qber * len(alice_raw_sifted_key))

    print(f"\n--- Point-to-Point Results ({distance_km} km) ---")
    print(f"Initial Pulses Sent: {num_pulses_per_link}")
    print(f"Raw Sifted Key Length: {len(alice_raw_sifted_key)}")
    print(f"Raw QBER: {qber:.4f} ({num_errors} errors)")

    if num_pulses_per_link > 0:
        raw_key_rate_per_pulse = len(alice_raw_sifted_key) / num_pulses_per_link
        print(f"Raw Sifted Key Rate (bits/pulse): {raw_key_rate_per_pulse:.4f}")

    total_time_s = (num_pulses_per_link * pulse_repetition_rate_ns_from_config) / 1e9
    if total_time_s > 0:
        raw_key_rate_bps = len(alice_raw_sifted_key) / total_time_s
        print(f"Raw Sifted Key Rate (bits/second): {raw_key_rate_bps:.2f} bps")
    else:
        print("Raw Sifted Key Rate (bits/second): N/A (too few pulses)")

    return len(alice_raw_sifted_key), qber

def run_multi_node_trusted_relay_simulation(num_pulses_per_link=10000, link_distance_km=10, num_relays=1,
                                            hardware_config_name=None): # Added hardware_config_name
    print(f"\n--- Running Multi-Node (Trusted Relay) QKD Simulation with {num_relays} relay(s) ---")

    # Load hardware configuration
    config_params = {}
    attenuation_db_per_km = HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM # Default fiber loss

    if hardware_config_name:
        config = HardwareConfigs.get_config(hardware_config_name)
        print(f"Using Hardware Configuration: {hardware_config_name} - {config.get('comment', '')}")
        config_params = {
            'avg_photon_number': config['mu'],
            'detector_efficiency': config['detector_efficiency'],
            'dark_count_rate': config['dark_count_rate_per_ns'],
            'phase_noise_std_dev': config['phase_noise_std_dev']
        }
        pulse_repetition_rate_ns_from_config = config['pulse_repetition_rate_ns']
        attenuation_db_per_km = config['attenuation_db_per_km']
    else:
        # Default parameters
        print("Using Default Hardware Parameters.")
        config_params = {
            'avg_photon_number': 0.2,
            'detector_efficiency': 0.9,
            'dark_count_rate': 1e-7,
            'phase_noise_std_dev': 1.5,
        }
        pulse_repetition_rate_ns_from_config = 1 # Default if no config name is given

    network = Network()

    sender_id = 'Alice'
    receiver_id = 'Bob'
    relay_ids = [f'Relay{i+1}' for i in range(num_relays)]
    all_node_ids = [sender_id] + relay_ids + [receiver_id]

    for node_id in all_node_ids:
        network.add_node(node_id, **config_params)
        
    for i in range(len(all_node_ids) - 1):
        node1_id = all_node_ids[i]
        node2_id = all_node_ids[i+1]
        network.connect_nodes(node1_id, node2_id, distance_km=link_distance_km,
                               attenuation_db_per_km=attenuation_db_per_km)

    path = all_node_ids

    final_end_to_end_raw_key, link_qbers = network.establish_end_to_end_raw_key(
        sender_id, receiver_id, path, num_pulses_per_link, pulse_repetition_rate_ns_from_config
    )

    print(f"\n--- Multi-Node Results ({num_relays} relays, {link_distance_km}km per link) ---")
    if final_end_to_end_raw_key is not None:
        print(f"End-to-End Raw Sifted Key Length: {len(final_end_to_end_raw_key)}")
        
        num_links = len(all_node_ids) - 1
        total_distance_km = num_links * link_distance_km
        total_pulses_generated_across_all_links = num_pulses_per_link * num_links

        print("\nLink QBERs:")
        if isinstance(link_qbers, dict) and link_qbers:
            for link_name, qber_value in link_qbers.items():
                print(f"   {link_name}: {qber_value:.4f}")
        else:
            print("   No link-specific QBERs available or link_qbers is not a dictionary/empty.")
        
        print(f"Total Network Distance: {total_distance_km} km")
        print(f"Total Pulses Generated (sum across links): {total_pulses_generated_across_all_links}")
        
        total_time_s = (total_pulses_generated_across_all_links * pulse_repetition_rate_ns_from_config) / 1e9
        
        if total_time_s > 0:
            end_to_end_raw_key_rate_bps = len(final_end_to_end_raw_key) / total_time_s
            print(f"End-to-End Raw Sifted Key Rate (bits/second): {end_to_end_raw_key_rate_bps:.2f} bps")
        else:
            print("End-to-end Raw Sifted Key Rate (bits/second): N/A (too few pulses)")
    else:
        print("End-to-End raw sifted key establishment failed.")
        
    return final_end_to_end_raw_key


if __name__ == "__main__":
    HardwareConfigs.list_configs()
    print("\n" + "="*70)

    # Example 1: Run with a specific configuration from the table
    print("           RUNNING POINT-TO-POINT QKD SIMULATION (Config: SNSPD_2100bps)")
    print("="*70)
    final_key_len_ptp_snspd, qber_ptp_snspd = run_point_to_point_simulation(
        distance_km=10, # Use the distance specified in the config's context
        num_pulses_per_link=10000, # You can adjust pulse count for better statistics
        hardware_config_name="SNSPD_2100bps"
    )

    print("\n" + "="*70)
    print("           RUNNING POINT-TO-POINT QKD SIMULATION (Config: APD)")
    print("="*70)
    final_key_len_ptp_apd, qber_ptp_apd = run_point_to_point_simulation(
        distance_km=10,
        num_pulses_per_link=10000,
        hardware_config_name="APD"
    )

    print("\n" + "="*70)
    print("           RUNNING MULTI-NODE (1 RELAY) QKD SIMULATION (Config: UltraLowNoise_SNSPD)")
    print("="*70)
    final_key_multi_node_1_relay_uln_snspd = run_multi_node_trusted_relay_simulation(
        link_distance_km=12.5, 
        num_relays=1,
        num_pulses_per_link=20000, 
        hardware_config_name="UltraLowNoise_SNSPD"
    )

    print("\n" + "="*70)
    print("           RUNNING MULTI-NODE (2 RELAYS) QKD SIMULATION (Config: InGaAsInP_APD_6perc_eff_100)")
    print("="*70)
    final_key_multi_node_2_relays_ingaas_apd = run_multi_node_trusted_relay_simulation(
        link_distance_km=5,
        num_relays=2,
        num_pulses_per_link=10000,
        hardware_config_name="InGaAsInP_APD_6perc_eff_100"
    )