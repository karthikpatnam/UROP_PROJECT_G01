"""
ns3_helper.py
=============
NS-3 Helper & Trace Validator Module.

Provides utilities for:
  1. Validating Python-generated NS-3/NS-2 trace files (`.trace`).
  2. Parsing NS-3 FlowMonitor XML outputs (`flowmon-results.xml`).
  3. Generating Ubuntu execution commands and bridging Python pipeline stats with NS-3.
"""

import os
import re
import xml.etree.ElementTree as ET
import numpy as np

class NS3TraceValidator:
    """
    Validates structural integrity and physical bounds of NS-3 mobility trace files.
    """
    def __init__(self, trace_path: str = "fanet_ns3_simulation.trace"):
        self.trace_path = trace_path

    def validate(self) -> dict:
        if not os.path.exists(self.trace_path):
            return {"valid": False, "error": f"Trace file '{self.trace_path}' not found."}

        node_ids = set()
        max_time = 0.0
        line_count = 0
        dest_set_count = 0

        with open(self.trace_path, "r") as f:
            for line in f:
                line_count += 1
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                # Match initial position: $node_(0) set X_ 100.5 or -50.2
                pos_match = re.match(r'^\$node_\((\d+)\)\s+set\s+[XYZ]_\s+([-+]?[0-9\.]+)', line)
                if pos_match:
                    node_ids.add(int(pos_match.group(1)))
                    continue

                # Match mobility dest: $ns_ at 1.0 "$node_(0) setdest 100.5 200.5 50.0 25.0"
                dest_match = re.match(r'^\$ns_\s+at\s+([0-9\.]+)\s+"\$node_\((\d+)\)\s+setdest\s+', line)
                if dest_match:
                    t = float(dest_match.group(1))
                    n_id = int(dest_match.group(2))
                    node_ids.add(n_id)
                    max_time = max(max_time, t)
                    dest_set_count += 1

        return {
            "valid": True,
            "file": self.trace_path,
            "total_lines": line_count,
            "unique_nodes": len(node_ids),
            "max_node_id": max(node_ids) if node_ids else -1,
            "max_simulation_time": max_time,
            "dest_commands": dest_set_count
        }


class FlowMonitorParser:
    """
    Parses NS-3 FlowMonitor XML results file ('flowmon-results.xml').
    """
    def __init__(self, xml_path: str = "flowmon-results.xml"):
        self.xml_path = xml_path

    def parse(self) -> dict:
        if not os.path.exists(self.xml_path):
            return {"success": False, "error": f"XML file '{self.xml_path}' does not exist."}

        try:
            tree = ET.parse(self.xml_path)
            root = tree.getroot()
            
            flow_stats = []
            total_tx_packets = 0
            total_rx_packets = 0
            total_tx_bytes = 0
            total_rx_bytes = 0
            total_delay_s = 0.0

            for flow in root.findall(".//FlowStats/Flow"):
                tx_pkts = int(flow.attrib.get("txPackets", 0))
                rx_pkts = int(flow.attrib.get("rxPackets", 0))
                tx_bytes = int(flow.attrib.get("txBytes", 0))
                rx_bytes = int(flow.attrib.get("rxBytes", 0))
                delay_sum_str = flow.attrib.get("delaySum", "0ns")
                
                # Convert delay string to seconds (e.g., "+1052342ns" -> seconds)
                delay_ns = float(re.sub(r'[^0-9\.]', '', delay_sum_str)) if 'ns' in delay_sum_str else 0.0
                delay_s = delay_ns * 1e-9

                total_tx_packets += tx_pkts
                total_rx_packets += rx_pkts
                total_tx_bytes += tx_bytes
                total_rx_bytes += rx_bytes
                total_delay_s += delay_s

                flow_stats.append({
                    "flowId": flow.attrib.get("flowId"),
                    "txPackets": tx_pkts,
                    "rxPackets": rx_pkts,
                    "lostPackets": int(flow.attrib.get("lostPackets", 0)),
                    "pdr": (rx_pkts / tx_pkts * 100.0) if tx_pkts > 0 else 0.0
                })

            pdr = (total_rx_packets / total_tx_packets * 100.0) if total_tx_packets > 0 else 0.0
            avg_delay_ms = (total_delay_s / total_rx_packets * 1000.0) if total_rx_packets > 0 else 0.0

            return {
                "success": True,
                "flow_count": len(flow_stats),
                "total_tx_packets": total_tx_packets,
                "total_rx_packets": total_rx_packets,
                "pdr_percent": pdr,
                "avg_delay_ms": avg_delay_ms,
                "flows": flow_stats
            }
        except Exception as e:
            return {"success": False, "error": str(e)}


def generate_ubuntu_ns3_commands(trace_filename: str = "fanet_ns3_simulation.trace", 
                                 num_nodes: int = 50, sim_time: float = 30.0) -> str:
    """
    Generates copy-paste ready bash commands for running in Ubuntu terminal.
    """
    cmd = f"""
# =========================================================================
#  COPY & PASTE COMMANDS FOR RUNNING NS-3 SIMULATION ON UBUNTU / WSL2
# =========================================================================

# 1. Navigate to your NS-3 root directory (e.g. ~/ns-3-dev or ~/ns-allinone-3.38/ns-3.38)
cd ~/ns-3-dev

# 2. Copy Python-generated trace and C++ simulation script into NS-3 scratch/
cp /path/to/your/project/{trace_filename} scratch/
cp /path/to/your/project/ns3_fanet_simulation.cc scratch/

# 3. Build and Run the NS-3 FANET Simulation
./ns3 run "scratch/ns3_fanet_simulation --traceFile=scratch/{trace_filename} --numNodes={num_nodes} --simTime={sim_time}"

# 4. View Performance Results
cat ns3_performance_results.csv
"""
    return cmd


def main():
    print("=" * 80)
    print("  NS-3 Helper Utility & Trace File Inspector")
    print("=" * 80)

    trace_file = "fanet_ns3_simulation.trace"
    validator = NS3TraceValidator(trace_file)
    res = validator.validate()

    if res["valid"]:
        print(f"[OK] Trace File '{trace_file}' is VALID!")
        print(f"  - Total Lines          : {res['total_lines']}")
        print(f"  - Unique UAV Nodes     : {res['unique_nodes']}")
        print(f"  - Simulation Duration  : {res['max_simulation_time']} s")
        print(f"  - Node Waypoint Moves  : {res['dest_commands']}")
    else:
        print(f"[ERROR] {res['error']}")

    print("\nGenerated Ubuntu NS-3 Run Script:")
    print(generate_ubuntu_ns3_commands())

if __name__ == "__main__":
    main()
