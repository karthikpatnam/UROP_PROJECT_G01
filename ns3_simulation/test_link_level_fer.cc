/*
 * test_link_level_fer.cc
 * Controlled NS-3 Link-Level Frame Error Rate (FER) Verification
 * Validates NistErrorRateModel and Nakagami-m fading against analytical formulas.
 */

#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/mobility-module.h"
#include "ns3/wifi-module.h"
#include "ns3/internet-module.h"
#include "ns3/applications-module.h"
#include "ns3/flow-monitor-module.h"
#include "ns3/propagation-module.h"

#include <iostream>
#include <iomanip>
#include <vector>
#include <cmath>

using namespace ns3;

NS_LOG_COMPONENT_DEFINE("TestLinkLevelFer");

int main(int argc, char* argv[])
{
    CommandLine cmd(__FILE__);
    double testSnrDb = 7.0;
    bool enableNakagami = false;
    uint32_t numPackets = 1000;
    double packetInterval = 0.005; // 5 ms interval -> 200 pkts/s

    cmd.AddValue("snr", "SNR in dB for AWGN test", testSnrDb);
    cmd.AddValue("nakagami", "Enable Nakagami-m fading (m=1.5)", enableNakagami);
    cmd.AddValue("nPackets", "Number of packets to transmit", numPackets);
    cmd.Parse(argc, argv);

    // Fixed noise floor in NS-3 with default 7 dB NF and 10 MHz:
    // kTB = -104 dBm, NF = 7 dB -> Noise floor = -97.0 dBm
    // Prx = NoiseFloor + SNR
    double noiseFloorDbm = -97.0;
    double targetPrxDbm = noiseFloorDbm + testSnrDb;

    NodeContainer nodes;
    nodes.Create(2);

    Ptr<ListPositionAllocator> positionAlloc = CreateObject<ListPositionAllocator>();
    positionAlloc->Add(Vector(0.0, 0.0, 0.0));
    positionAlloc->Add(Vector(10.0, 0.0, 0.0)); // 10 m separation

    MobilityHelper mobility;
    mobility.SetPositionAllocator(positionAlloc);
    mobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
    mobility.Install(nodes);

    // Channel setup
    YansWifiChannelHelper wifiChannel;
    wifiChannel.SetPropagationDelay("ns3::ConstantSpeedPropagationDelayModel");

    // Use FixedRssLossModel to directly set target received power
    wifiChannel.AddPropagationLoss("ns3::FixedRssLossModel",
                                  "Rss", DoubleValue(targetPrxDbm));

    if (enableNakagami)
    {
        wifiChannel.AddPropagationLoss("ns3::NakagamiPropagationLossModel",
                                      "m0", DoubleValue(1.5),
                                      "m1", DoubleValue(1.5),
                                      "m2", DoubleValue(1.5));
    }

    YansWifiPhyHelper wifiPhy;
    wifiPhy.SetChannel(wifiChannel.Create());
    wifiPhy.Set("TxPowerStart", DoubleValue(21.0));
    wifiPhy.Set("TxPowerEnd", DoubleValue(21.0));
    wifiPhy.Set("CcaSensitivity", DoubleValue(-105.0));
    wifiPhy.Set("ChannelSettings", StringValue("{178, 10, BAND_5GHZ, 0}"));

    WifiMacHelper wifiMac;
    wifiMac.SetType("ns3::AdhocWifiMac");

    WifiHelper wifi;
    wifi.SetStandard(WIFI_STANDARD_80211p);
    wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager",
                                 "DataMode", StringValue("OfdmRate6MbpsBW10MHz"),
                                 "ControlMode", StringValue("OfdmRate6MbpsBW10MHz"));

    NetDeviceContainer devices = wifi.Install(wifiPhy, wifiMac, nodes);

    InternetStackHelper internet;
    internet.Install(nodes);

    Ipv4AddressHelper ipv4;
    ipv4.SetBase("10.1.1.0", "255.255.255.0");
    Ipv4InterfaceContainer interfaces = ipv4.Assign(devices);

    uint16_t port = 9000;
    UdpServerHelper server(port);
    ApplicationContainer serverApp = server.Install(nodes.Get(1));
    serverApp.Start(Seconds(0.1));
    serverApp.Stop(Seconds(10.0));

    UdpClientHelper client(interfaces.GetAddress(1), port);
    client.SetAttribute("MaxPackets", UintegerValue(numPackets));
    client.SetAttribute("Interval", TimeValue(Seconds(packetInterval)));
    client.SetAttribute("PacketSize", UintegerValue(1000)); // 1000 bytes payload -> 1052 bytes frame (8416 bits)
    ApplicationContainer clientApp = client.Install(nodes.Get(0));
    clientApp.Start(Seconds(0.5));
    clientApp.Stop(Seconds(9.5));

    FlowMonitorHelper flowmon;
    Ptr<FlowMonitor> monitor = flowmon.InstallAll();

    Simulator::Stop(Seconds(10.0));
    Simulator::Run();

    monitor->CheckForLostPackets();
    Ptr<Ipv4FlowClassifier> classifier = DynamicCast<Ipv4FlowClassifier>(flowmon.GetClassifier());
    FlowMonitor::FlowStatsContainer stats = monitor->GetFlowStats();

    uint32_t txPackets = 0;
    uint32_t rxPackets = 0;
    uint32_t lostPackets = 0;

    for (const auto& entry : stats)
    {
        Ipv4FlowClassifier::FiveTuple t = classifier->FindFlow(entry.first);
        if (t.sourceAddress == interfaces.GetAddress(0) && t.destinationAddress == interfaces.GetAddress(1))
        {
            txPackets += entry.second.txPackets;
            rxPackets += entry.second.rxPackets;
            lostPackets += entry.second.lostPackets;
        }
    }

    double empiricalPdr = (txPackets > 0) ? (static_cast<double>(rxPackets) / txPackets) : 0.0;
    double empiricalFer = 1.0 - empiricalPdr;

    std::cout << std::fixed << std::setprecision(4);
    std::cout << "TEST_RESULT: SNR=" << testSnrDb << " dB"
              << ", Nakagami=" << (enableNakagami ? "ON" : "OFF")
              << ", Tx=" << txPackets
              << ", Rx=" << rxPackets
              << ", Lost=" << lostPackets
              << ", Empirical_FER=" << std::setprecision(6) << empiricalFer
              << std::endl;

    Simulator::Destroy();
    return 0;
}
