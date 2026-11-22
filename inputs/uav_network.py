"""
uav_network.py
================
UAV Network Simulation Module for Flying Ad-Hoc Networks (FANETs).

Features:
  - 3D Spatial UAV Node representation (Position, Velocity, Energy, Queue).
  - Gauss-Markov 3D Mobility Model.
  - Wireless Physical Channel Modeling (3D Euclidean Distance, Friis/Free-space Path Loss, SNR).
  - Energy Depletion Model (Transmission & Reception per packet).
  - NS-3 Mobility Trace Exporter.
"""

import numpy as np

class UAVNode:
    def __init__(self, node_id: int, initial_pos: np.ndarray, initial_vel: np.ndarray, 
                 initial_energy: float = 100.0, tx_range: float = 300.0):
        self.node_id = node_id
        self.position = np.array(initial_pos, dtype=float)  # [x, y, z] in meters
        self.velocity = np.array(initial_vel, dtype=float)  # [vx, vy, vz] in m/s
        self.initial_energy = float(initial_energy)         # Joules or %
        self.residual_energy = float(initial_energy)        # Current residual energy
        self.baseline_tx_range = float(tx_range)            # Base communication range (m)
        self.tx_range = float(tx_range)                     # Current communication range (m)
        self.tx_power_dbm = 21.0                            # Current transmission power (dBm)
        self.role = "UNASSIGNED"                            # "CH", "CM", or "UNASSIGNED"
        self.cluster_id = -1                                # ID of associated CH (-1 if none)
        
        # Historical performance metrics
        self.historical_pdr = 0.95
        self.packets_sent = 0
        self.packets_received = 0

    def adapt_transmission_power(self, local_density: int):
        """
        Dynamically adjusts transmission power and range based on local node density.
        - High local density -> lower power and range to save energy and avoid collision.
        - Low local density -> higher power and range to maintain connectivity.
        """
        baseline_power = 21.0  # dBm
        # Adaptive adjustment factor: decreases power as neighbor density increases
        power_reduction = 10.0 * np.log10(1.0 + 0.5 * local_density)
        self.tx_power_dbm = max(10.0, min(24.0, baseline_power - power_reduction))
        
        # Calculate dynamic transmission range based on transmission power change
        power_ratio = 10 ** ((self.tx_power_dbm - baseline_power) / 20.0)
        self.tx_range = max(100.0, min(400.0, self.baseline_tx_range * power_ratio))

    @property
    def speed(self) -> float:
        return float(np.linalg.norm(self.velocity))

    @property
    def residual_energy_ratio(self) -> float:
        return max(0.0, self.residual_energy / self.initial_energy)

    def __repr__(self):
        return f"<UAVNode id={self.node_id} pos={np.round(self.position,1)} speed={self.speed:.1f}m/s energy={self.residual_energy_ratio*100:.1f}% role={self.role} tx_power={self.tx_power_dbm:.1f}dBm tx_range={self.tx_range:.1f}m>"


class GaussMarkov3DMobility:
    """
    3D Gauss-Markov Mobility Model for dynamic FANET UAV swarms.
    Ensures smooth transitions in speed, pitch, and yaw over time.
    """
    def __init__(self, bounds: np.ndarray, alpha: float = 0.75, mean_speed: float = 25.0, 
                 speed_std: float = 5.0, bounds_margin: float = 50.0):
        self.bounds = np.array(bounds, dtype=float)  # [[x_min, x_max], [y_min, y_max], [z_min, z_max]]
        self.alpha = alpha
        self.mean_speed = mean_speed
        self.speed_std = speed_std
        self.margin = bounds_margin

    def update_nodes(self, nodes: list, dt: float = 1.0):
        for node in nodes:
            # Memory parameter alpha controls randomness vs smooth directional continuation
            random_noise = np.random.normal(0, self.speed_std, size=3)
            mean_vel = (node.velocity / (node.speed + 1e-5)) * self.mean_speed
            
            # Velocity update equation: v(t) = alpha * v(t-1) + (1-alpha)*mean_vel + sqrt(1-alpha^2)*w
            new_vel = self.alpha * node.velocity + (1 - self.alpha) * mean_vel + np.sqrt(1 - self.alpha**2) * random_noise
            
            # Boundary reflection check
            new_pos = node.position + new_vel * dt
            for i in range(3):
                if new_pos[i] < self.bounds[i][0] + self.margin:
                    new_vel[i] = abs(new_vel[i])
                    new_pos[i] = self.bounds[i][0] + self.margin
                elif new_pos[i] > self.bounds[i][1] - self.margin:
                    new_vel[i] = -abs(new_vel[i])
                    new_pos[i] = self.bounds[i][1] - self.margin
            
            node.velocity = new_vel
            node.position = new_pos


class FANETEnvironment:
    """
    Simulates the 3D FANET Wireless Communication Environment & Physical Layer parameters.
    """
    def __init__(self, num_nodes: int = 50, area_size: float = 1000.0, max_altitude: float = 300.0,
                 tx_power_dbm: float = 21.0, carrier_freq_ghz: float = 2.4, bandwidth_mhz: float = 1.0):
        self.num_nodes = num_nodes
        self.area_size = area_size
        self.max_altitude = max_altitude
        self.bounds = np.array([[0, area_size], [0, area_size], [30.0, max_altitude]])
        
        # Physical Layer Parameters
        self.tx_power_dbm = tx_power_dbm
        self.tx_power_mw = 10 ** (tx_power_dbm / 10.0)
        self.fc = carrier_freq_ghz * 1e9  # Hz
        self.bandwidth = bandwidth_mhz * 1e6  # Hz
        self.noise_floor_dbm = -174 + 10 * np.log10(self.bandwidth)  # Thermal noise floor
        self.noise_floor_mw = 10 ** (self.noise_floor_dbm / 10.0)
        
        # Energy Model Parameters (First-order Radio Model)
        self.elec_energy_per_bit = 50e-9   # 50 nJ/bit for circuit electronics
        self.fs_energy_per_bit = 10e-12    # 10 pJ/bit/m^2 for free space amplifier
        self.mp_energy_per_bit = 0.0013e-12 # 0.0013 pJ/bit/m^4 for multipath amplifier
        
        self.mobility_model = GaussMarkov3DMobility(self.bounds)
        self.nodes = self._initialize_nodes()
        self.adapt_all_transmission_powers()

    def _initialize_nodes(self) -> list:
        nodes = []
        for i in range(self.num_nodes):
            pos = np.array([
                np.random.uniform(self.bounds[0][0], self.bounds[0][1]),
                np.random.uniform(self.bounds[1][0], self.bounds[1][1]),
                np.random.uniform(self.bounds[2][0], self.bounds[2][1])
            ])
            # Velocity: speed between 10 m/s and 50 m/s in random 3D direction
            speed = np.random.uniform(10.0, 50.0)
            direction = np.random.normal(0, 1, size=3)
            direction /= (np.linalg.norm(direction) + 1e-5)
            vel = direction * speed
            
            initial_energy = np.random.uniform(80.0, 100.0)  # Initial battery % or Joules
            node = UAVNode(node_id=i, initial_pos=pos, initial_vel=vel, initial_energy=initial_energy)
            nodes.append(node)
        return nodes

    def adapt_all_transmission_powers(self):
        """Calculates neighbor densities and adjusts node transmission powers accordingly."""
        dist_matrix = self.compute_distance_matrix()
        for i, node in enumerate(self.nodes):
            distances_to_others = dist_matrix[i]
            neighbor_indices = np.where((distances_to_others <= node.baseline_tx_range) & (distances_to_others > 0))[0]
            density = len(neighbor_indices)
            node.adapt_transmission_power(density)

    def step_mobility(self, dt: float = 1.0):
        self.mobility_model.update_nodes(self.nodes, dt=dt)
        self.adapt_all_transmission_powers()

    def compute_distance_matrix(self) -> np.ndarray:
        positions = np.array([node.position for node in self.nodes])
        # N x N distance matrix
        diff = positions[:, np.newaxis, :] - positions[np.newaxis, :, :]
        dist_matrix = np.linalg.norm(diff, axis=-1)
        return dist_matrix

    def compute_3d_kinematic_let(self, node_i: UAVNode, node_j: UAVNode) -> float:
        """
        Computes 3D Kinematic Link Expiration Time (LET) between node i and node j.
        LET estimates how long UAV i and UAV j will maintain communication range R.
        """
        R = min(node_i.tx_range, node_j.tx_range)
        delta_p = node_i.position - node_j.position  # [dx, dy, dz]
        delta_v = node_i.velocity - node_j.velocity  # [dvx, dvy, dvz]

        a = np.dot(delta_v, delta_v)
        b = 2.0 * np.dot(delta_p, delta_v)
        c = np.dot(delta_p, delta_p) - R**2

        if a < 1e-5:  # Virtually identical velocity vectors (zero relative motion)
            if np.linalg.norm(delta_p) <= R:
                return 100.0  # Max stable link horizon (seconds)
            else:
                return 0.0

        disc = b**2 - 4.0 * a * c
        if disc < 0:
            return 0.0  # Links do not intersect range sphere

        let = (-b + np.sqrt(disc)) / (2.0 * a)
        return float(max(0.0, min(100.0, let)))

    def compute_let_matrix(self) -> np.ndarray:
        """Computes N x N Link Expiration Time matrix for all node pairs."""
        N = len(self.nodes)
        let_matrix = np.zeros((N, N), dtype=float)
        for i in range(N):
            for j in range(N):
                if i == j:
                    let_matrix[i, j] = 100.0
                else:
                    let_matrix[i, j] = self.compute_3d_kinematic_let(self.nodes[i], self.nodes[j])
        return let_matrix

    def compute_path_loss(self, distance: float) -> float:
        """Friis Free Space Path Loss model (dB)."""
        if distance <= 0.0:
            return 0.0
        c = 3e8  # Speed of light
        fspl = 20 * np.log10(distance) + 20 * np.log10(self.fc) + 20 * np.log10(4 * np.pi / c)
        return float(fspl)

    def compute_snr(self, distance: float) -> float:
        """Signal-to-Noise Ratio (SNR in dB)."""
        pl = self.compute_path_loss(distance)
        rx_power_dbm = self.tx_power_dbm - pl
        snr_db = rx_power_dbm - self.noise_floor_dbm
        return float(snr_db)

    def consume_transmission_energy(self, sender_id: int, receiver_distance: float, packet_size_bits: int = 1024 * 8):
        """Drains transmission energy according to distance, packet size, and dynamic tx power."""
        sender = self.nodes[sender_id]
        if receiver_distance < 87.0: # d0 threshold
            tx_energy = packet_size_bits * (self.elec_energy_per_bit + self.fs_energy_per_bit * (receiver_distance ** 2))
        else:
            tx_energy = packet_size_bits * (self.elec_energy_per_bit + self.mp_energy_per_bit * (receiver_distance ** 4))
        
        # Scale energy consumption by current dynamic transmission power ratio (compared to 21 dBm base)
        baseline_power_mw = 10 ** (21.0 / 10.0)
        current_power_mw = 10 ** (sender.tx_power_dbm / 10.0)
        power_ratio = current_power_mw / baseline_power_mw
        
        sender.residual_energy = max(0.0, sender.residual_energy - (tx_energy * 0.001 * power_ratio)) # Normalized drain

    def consume_reception_energy(self, receiver_id: int, packet_size_bits: int = 1024 * 8):
        """Drains reception energy for processing incoming packets."""
        receiver = self.nodes[receiver_id]
        rx_energy = packet_size_bits * self.elec_energy_per_bit
        receiver.residual_energy = max(0.0, receiver.residual_energy - (rx_energy * 0.001))

    def export_ns3_trace(self, filepath: str, duration_sec: int = 30, dt: float = 1.0):
        """
        Exports simulation node positions to an NS-3 / NS-2 TCL compatible mobility trace format.
        """
        with open(filepath, "w") as f:
            f.write("# NS-3 / NS-2 Mobility Trace File generated by FANET Simulator\n")
            f.write(f"# Nodes: {self.num_nodes}, Area: {self.area_size}x{self.area_size}x{self.max_altitude}m\n\n")
            
            for t in range(duration_sec):
                time_stamp = float(t * dt)
                for node in self.nodes:
                    x, y, z = node.position
                    f.write(f"$node_({node.node_id}) set X_ {x:.2f}\n")
                    f.write(f"$node_({node.node_id}) set Y_ {y:.2f}\n")
                    f.write(f"$node_({node.node_id}) set Z_ {z:.2f}\n")
                    f.write(f"$ns_ at {time_stamp:.1f} \"$node_({node.node_id}) setdest {x:.2f} {y:.2f} {z:.2f} {node.speed:.2f}\"\n")
                self.step_mobility(dt)
        print(f"[OK] Exported NS-3 Mobility Trace to {filepath}")
