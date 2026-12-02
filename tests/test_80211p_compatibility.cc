/*
 * Phase 5 Gate 0.1: IEEE 802.11p Compatibility and Radio Configuration Verification
 *
 * Verifies:
 * 1. IEEE 802.11p standard configuration (WIFI_STANDARD_80211p)
 * 2. 5.890 GHz center frequency (Channel 178)
 * 3. 10 MHz channel bandwidth
 * 4. 21.0 dBm transmission power
 * 5. Friis propagation loss model + Nakagami-m fast fading (m = 1.5)
 * 6. OfdmRate6MbpsBW10MHz constant rate wifi manager
 * 7. AdhocWifiMac for decentralized FANET ad-hoc communications
 * 8. FlowMonitor end-to-end telemetry (Tx, Rx, PDR, Delay)
 */

#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/mobility-module.h"
#include "ns3/wifi-module.h"
#include "ns3/internet-module.h"
#include "ns3/applications-module.h"
#include "ns3/flow-monitor-module.h"
#include <iostream>
#include <iomanip>
#include <cassert>

using namespace ns3;

int main(int argc, char* argv[])
{
    std::cout << "================================================================" << std::endl;
    std::cout << "[PHASE 5 GATE 0.1] IEEE 802.11p Minimal Verification Test" << std::endl;
    std::cout << "================================================================" << std::endl;

    // 1. Create 2 Nodes (Static Pair separated by 50 meters)
    NodeContainer nodes;
    nodes.Create(2);

    MobilityHelper mobility;
    Ptr<ListPositionAllocator> positionAlloc = CreateObject<ListPositionAllocator>();
    positionAlloc->Add(Vector(0.0, 0.0, 10.0));   // Node 0 at (0, 0, 10m)
    positionAlloc->Add(Vector(50.0, 0.0, 10.0));  // Node 1 at (50, 0, 10m) - separation: 50.0 m
    mobility.SetPositionAllocator(positionAlloc);
    mobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
    mobility.Install(nodes);

    // 2. Configure Wireless Channel
    YansWifiChannelHelper wifiChannel;
    wifiChannel.SetPropagationDelay("ns3::ConstantSpeedPropagationDelayModel");
    // Friis Path Loss at 5.890 GHz
    wifiChannel.AddPropagationLoss("ns3::FriisPropagationLossModel",
                                  "Frequency", DoubleValue(5.890e9));
    // Nakagami-m Fast Fading with m0 = m1 = m2 = 1.5
    wifiChannel.AddPropagationLoss("ns3::NakagamiPropagationLossModel",
                                  "m0", DoubleValue(1.5),
                                  "m1", DoubleValue(1.5),
                                  "m2", DoubleValue(1.5));

    // 3. Configure Wireless PHY
    YansWifiPhyHelper wifiPhy;
    wifiPhy.SetChannel(wifiChannel.Create());
    wifiPhy.Set("TxPowerStart", DoubleValue(21.0)); // 21 dBm Tx power
    wifiPhy.Set("TxPowerEnd", DoubleValue(21.0));
    // Channel 178, 10 MHz width, 5 GHz band (Center frequency 5890 MHz)
    wifiPhy.Set("ChannelSettings", StringValue("{178, 10, BAND_5GHZ, 0}"));

    // 4. Configure MAC and Station Manager
    WifiMacHelper wifiMac;
    wifiMac.SetType("ns3::AdhocWifiMac");

    WifiHelper wifi;
    wifi.SetStandard(WIFI_STANDARD_80211p);
    wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager",
                                 "DataMode", StringValue("OfdmRate6MbpsBW10MHz"),
                                 "ControlMode", StringValue("OfdmRate6MbpsBW10MHz"));

    NetDeviceContainer devices = wifi.Install(wifiPhy, wifiMac, nodes);

    // Verify PHY configuration attributes on installed device
    Ptr<NetDevice> dev0 = devices.Get(0);
    Ptr<WifiNetDevice> wifiDev0 = DynamicCast<WifiNetDevice>(dev0);
    Ptr<WifiPhy> phy0 = wifiDev0->GetPhy();

    uint16_t channelNum = phy0->GetChannelNumber();
    uint16_t channelWidth = phy0->GetChannelWidth();
    uint16_t frequencyMHz = phy0->GetFrequency();
    double txPower = phy0->GetTxPowerStart();

    std::cout << "[PHY VERIFICATION]" << std::endl;
    std::cout << "  Channel Number : " << channelNum << " (Expected: 178)" << std::endl;
    std::cout << "  Channel Width  : " << channelWidth << " MHz (Expected: 10 MHz)" << std::endl;
    std::cout << "  Frequency      : " << frequencyMHz << " MHz (Expected: 5890 MHz)" << std::endl;
    std::cout << "  Tx Power       : " << txPower << " dBm (Expected: 21 dBm)" << std::endl;

    assert(channelNum == 178);
    assert(channelWidth == 10);
    assert(frequencyMHz == 5890);
    assert(txPower == 21.0);

    // 5. Install Internet Stack
    InternetStackHelper internet;
    internet.Install(nodes);

    Ipv4AddressHelper ipv4;
    ipv4.SetBase("10.1.1.0", "255.255.255.0");
    Ipv4InterfaceContainer interfaces = ipv4.Assign(devices);

    // 6. Setup UDP Application (Node 0 sends 100 packets to Node 1 at 10 Hz)
    uint16_t port = 4000;
    UdpServerHelper server(port);
    ApplicationContainer serverApp = server.Install(nodes.Get(1));
    serverApp.Start(Seconds(0.5));
    serverApp.Stop(Seconds(12.0));

    uint32_t packetSize = 512; // 512 bytes payload
    uint32_t maxPackets = 100; // 100 packets
    Time interval = MilliSeconds(100); // 100 ms interval (10 Hz)

    UdpClientHelper client(interfaces.GetAddress(1), port);
    client.SetAttribute("MaxPackets", UintegerValue(maxPackets));
    client.SetAttribute("Interval", TimeValue(interval));
    client.SetAttribute("PacketSize", UintegerValue(packetSize));

    ApplicationContainer clientApp = client.Install(nodes.Get(0));
    clientApp.Start(Seconds(1.0));
    clientApp.Stop(Seconds(11.0));

    // 7. Install FlowMonitor for packet-level ground truth QoS telemetry
    FlowMonitorHelper flowmonHelper;
    Ptr<FlowMonitor> flowmon = flowmonHelper.InstallAll();

    // 8. Run Simulation
    Simulator::Stop(Seconds(12.0));
    Simulator::Run();

    // 9. Collect and Verify Telemetry
    flowmon->CheckForLostPackets();
    Ptr<Ipv4FlowClassifier> classifier = DynamicCast<Ipv4FlowClassifier>(flowmonHelper.GetClassifier());
    std::map<FlowId, FlowMonitor::FlowStats> stats = flowmon->GetFlowStats();

    uint32_t totalTx = 0;
    uint32_t totalRx = 0;
    double meanDelayMs = 0.0;
    double pdr = 0.0;

    for (const auto& entry : stats)
    {
        Ipv4FlowClassifier::FiveTuple t = classifier->FindFlow(entry.first);
        if (t.destinationPort == port)
        {
            totalTx += entry.second.txPackets;
            totalRx += entry.second.rxPackets;
            if (entry.second.rxPackets > 0)
            {
                meanDelayMs = (entry.second.delaySum.GetSeconds() / entry.second.rxPackets) * 1000.0;
            }
        }
    }

    if (totalTx > 0)
    {
        pdr = static_cast<double>(totalRx) / static_cast<double>(totalTx);
    }

    std::cout << "[QoS TELEMETRY VERIFICATION]" << std::endl;
    std::cout << "  Packets Transmitted (Tx) : " << totalTx << " (Expected: 100)" << std::endl;
    std::cout << "  Packets Received (Rx)    : " << totalRx << std::endl;
    std::cout << "  Packet Delivery Ratio    : " << std::fixed << std::setprecision(4) << pdr << std::endl;
    std::cout << "  Mean End-to-End Delay    : " << std::fixed << std::setprecision(3) << meanDelayMs << " ms" << std::endl;

    Simulator::Destroy();

    // Acceptance Assertions
    assert(totalTx == 100);
    assert(totalRx > 0);
    assert(pdr > 0.0);
    assert(pdr <= 1.0);

    std::cout << "================================================================" << std::endl;
    std::cout << "[PASS] IEEE 802.11p Minimal Test PASSED Successfully!" << std::endl;
    std::cout << "================================================================" << std::endl;

    return 0;
}
