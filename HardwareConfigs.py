import math

class HardwareConfigs:
    DEFAULT_MU = 0.2  # Average photon number for weak coherent pulses
    DEFAULT_PHASE_NOISE_STD_DEV = math.radians(45) 
    DEFAULT_ATTENUATION_DB_PER_KM = 0.2 # Standard SMF-28 fiber loss

    @staticmethod
    def get_config(name):

        configs = {
            "APD": { 
                "detector_type": "APD",
                "detector_efficiency": 0.15, # Typical APD efficiency
                "dark_count_rate_per_ns": 100 / 1e9, # Example: 100 counts/sec = 100/1e9 counts/ns
                "mu": HardwareConfigs.DEFAULT_MU,
                "phase_noise_std_dev": HardwareConfigs.DEFAULT_PHASE_NOISE_STD_DEV,
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM,
                "pulse_repetition_rate_ns": 1, # Implied by typical telecom rates
                "comment": "Based on 'our work' APD, 80km"
            },
            "SNSPD_2100bps": { # DPS Fiber SNSPD 90km, 2100bps [8]
                "detector_type": "SNSPD",
                "detector_efficiency": 0.9, # High efficiency for SNSPD
                "dark_count_rate_per_ns": 1 / 1e9, # Example very low DCR for SNSPD (1 count/sec)
                "mu": HardwareConfigs.DEFAULT_MU,
                "phase_noise_std_dev": HardwareConfigs.DEFAULT_PHASE_NOISE_STD_DEV,
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM,
                "pulse_repetition_rate_ns": 1,
                "comment": "Based on SNSPD from [8], 90km"
            },
            "InGaAs_APD_9000bps": { # DPS Fiber InGaAs APD 25km, 9000bps [33]
                "detector_type": "InGaAs APD",
                "detector_efficiency": 0.20,
                "dark_count_rate_per_ns": 100 / 1e9,
                "mu": HardwareConfigs.DEFAULT_MU,
                "phase_noise_std_dev": HardwareConfigs.DEFAULT_PHASE_NOISE_STD_DEV,
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM,
                "pulse_repetition_rate_ns": 1,
                "comment": "Based on InGaAs APD from [33], 25km"
            },
            "InGaAsInP_APD_6perc_eff_100": { # DPS Fiber InGaAs/InP APD (6% eff) 100-160km, 24000-490bps [36]
                "detector_type": "InGaAs/InP APD (6% eff)",
                "detector_efficiency": 0.06, # Directly given
                "dark_count_rate_per_ns": 100 / 1e9, # Estimate DCR
                "mu": HardwareConfigs.DEFAULT_MU,
                "phase_noise_std_dev": HardwareConfigs.DEFAULT_PHASE_NOISE_STD_DEV,
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM,
                "pulse_repetition_rate_ns": 1,
                "comment": "Based on InGaAs/InP APD from [36], 100-160km range (use 100km for initial simulation)"
            },
            "SNSPD_12_1bps": { # DPS Fiber SNSPD 200km, 12.1bps [37]
                "detector_type": "SNSPD",
                "detector_efficiency": 0.85,
                "dark_count_rate_per_ns": 0.5 / 1e9, # Very low DCR
                "mu": HardwareConfigs.DEFAULT_MU,
                "phase_noise_std_dev": HardwareConfigs.DEFAULT_PHASE_NOISE_STD_DEV,
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM,
                "pulse_repetition_rate_ns": 1,
                "comment": "Based on SNSPD from [37], 200km"
            },
            "UltraLowNoise_SNSPD": { # DPS Fiber Ultra low noise SNSPD 250km [38] (Key Rate not given directly, indicated by #)
                "detector_type": "Ultra Low Noise SNSPD",
                "detector_efficiency": 0.9,
                "dark_count_rate_per_ns": 0.01 / 1e9, # Ultra low DCR: 0.01 counts/sec
                "mu": HardwareConfigs.DEFAULT_MU,
                "phase_noise_std_dev": math.radians(0.01), # Assuming very low noise for "ultra low noise"
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM,
                "pulse_repetition_rate_ns": 1,
                "comment": "Based on Ultra low noise SNSPD from [38], 250km"
            },
        }
        config = configs.get(name)
        if config is None:
            raise ValueError(f"Hardware configuration '{name}' not found.")
        return config

    @staticmethod
    def list_configs():
        print("Available Hardware Configurations:")
        for name in HardwareConfigs.get_all_configs().keys():
            print(f"- {name}")

    @staticmethod
    def get_all_configs():
        return {
            "APD": HardwareConfigs.get_config_data("APD"),
            "SNSPD_2100bps": HardwareConfigs.get_config_data("SNSPD_90km_2100bps"),
            "InGaAs_APD_9000bps": HardwareConfigs.get_config_data("InGaAs_APD_9000bps_25km"),
            "InGaAsInP_APD_6perc_eff_100": HardwareConfigs.get_config_data("InGaAsInP_APD_6perc_eff_100"),
            "SNSPD_12_1bps": HardwareConfigs.get_config_data("SNSPD_12_1bps"),
            "UltraLowNoise_SNSPD": HardwareConfigs.get_config_data("UltraLowNoise_SNSPD_250km"),
        }

    @staticmethod
    def get_config_data(name):
        _configs = {
            "APD": {
                "detector_type": "APD", "detector_efficiency": 0.15, "dark_count_rate_per_ns": 100 / 1e9,
                "mu": HardwareConfigs.DEFAULT_MU, "phase_noise_std_dev": HardwareConfigs.DEFAULT_PHASE_NOISE_STD_DEV,
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM, "pulse_repetition_rate_ns": 1,
                "comment": "Based on 'our work' APD, 80km"
            },
            "SNSPD_2100bps": {
                "detector_type": "SNSPD", "detector_efficiency": 0.9, "dark_count_rate_per_ns": 1 / 1e9,
                "mu": HardwareConfigs.DEFAULT_MU, "phase_noise_std_dev": HardwareConfigs.DEFAULT_PHASE_NOISE_STD_DEV,
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM, "pulse_repetition_rate_ns": 1,
                "comment": "Based on SNSPD from [8], 90km"
            },
            "InGaAs_APD_9000bps": {
                "detector_type": "InGaAs APD", "detector_efficiency": 0.20, "dark_count_rate_per_ns": 100 / 1e9,
                "mu": HardwareConfigs.DEFAULT_MU, "phase_noise_std_dev": HardwareConfigs.DEFAULT_PHASE_NOISE_STD_DEV,
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM, "pulse_repetition_rate_ns": 1,
                "comment": "Based on InGaAs APD from [33], 25km"
            },
            "InGaAsInP_APD_6perc_eff_100": {
                "detector_type": "InGaAs/InP APD (6% eff)", "detector_efficiency": 0.06, "dark_count_rate_per_ns": 100 / 1e9,
                "mu": HardwareConfigs.DEFAULT_MU, "phase_noise_std_dev": HardwareConfigs.DEFAULT_PHASE_NOISE_STD_DEV,
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM, "pulse_repetition_rate_ns": 1,
                "comment": "Based on InGaAs/InP APD from [36], 100-160km range (use 100km for initial simulation)"
            },
            "SNSPD_12_1bps": {
                "detector_type": "SNSPD", "detector_efficiency": 0.85, "dark_count_rate_per_ns": 0.5 / 1e9,
                "mu": HardwareConfigs.DEFAULT_MU, "phase_noise_std_dev": HardwareConfigs.DEFAULT_PHASE_NOISE_STD_DEV,
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM, "pulse_repetition_rate_ns": 1,
                "comment": "Based on SNSPD from [37], 200km"
            },
            "UltraLowNoise_SNSPD_250km": {
                "detector_type": "Ultra Low Noise SNSPD", "detector_efficiency": 0.9, "dark_count_rate_per_ns": 0.01 / 1e9,
                "mu": HardwareConfigs.DEFAULT_MU, "phase_noise_std_dev": math.radians(0.01),
                "attenuation_db_per_km": HardwareConfigs.DEFAULT_ATTENUATION_DB_PER_KM, "pulse_repetition_rate_ns": 1,
                "comment": "Based on Ultra low noise SNSPD from [38], 250km"
            }
        }
        return _configs.get(name)