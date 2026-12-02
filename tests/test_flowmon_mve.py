"""
Test FlowMonitor Parser and CHK-5 Zero-Packet Graceful Handling.
"""
import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from implementations.resources.ns3_helper import FlowMonitorParser


def test_mve_run1_flowmon():
    xml_path = "outputs/phase5_gate1_mve/mve_run1_flowmon-results.xml"
    assert os.path.exists(xml_path), f"File {xml_path} does not exist"
    parser = FlowMonitorParser(xml_path)
    res = parser.parse()
    assert res["success"] is True
    assert res["total_tx_packets"] == 6747
    assert res["total_rx_packets"] == 6747
    assert res["pdr_percent"] == 100.0
    assert res["avg_delay_ms"] > 0.0
    assert res["avg_delay_ms"] < 1000.0


def test_chk5_zero_packet_graceful():
    xml_content = (
        '<?xml version="1.0" ?>\n'
        '<FlowMonitor>\n'
        '  <FlowStats>\n'
        '    <Flow flowId="1" txPackets="100" rxPackets="0" lostPackets="100" txBytes="102400" rxBytes="0" delaySum="+0.0ns">\n'
        '    </Flow>\n'
        '  </FlowStats>\n'
        '</FlowMonitor>'
    )
    with tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False) as f:
        f.write(xml_content)
        tmp_name = f.name

    try:
        parser = FlowMonitorParser(tmp_name)
        res = parser.parse()
        assert res["success"] is True
        assert res["total_tx_packets"] == 100
        assert res["total_rx_packets"] == 0
        assert res["pdr_percent"] == 0.0
        assert res["avg_delay_ms"] == 0.0
    finally:
        if os.path.exists(tmp_name):
            os.remove(tmp_name)


if __name__ == "__main__":
    test_mve_run1_flowmon()
    print("test_mve_run1_flowmon PASSED")
    test_chk5_zero_packet_graceful()
    print("test_chk5_zero_packet_graceful PASSED (CHK-5 Verified)")
