/*
 * fanet_swarm20_pilot.cc
 * Phase 5 Gate 2A: Controlled 20-Node Feasibility Pilot Simulation
 * 
 * Architecture:
 * - 20 UAV nodes loaded via Ns2MobilityHelper (RPGM-GM trace)
 * - IEEE 802.11p OCB Mode (10 MHz, 5.890 GHz, OfdmRate6MbpsBW10MHz, 21 dBm)
 * - Friis Free Space + Nakagami-m (m=1.5) Fast Fading
 * - NistErrorRateModel for physical frame reception
 * - AODV Multi-Hop Routing Protocol
 * - 12 Unicast Telemetry Flows (8 Intra-Cluster + 4 Inter-Cluster Multi-Hop)
 * - Full FlowMonitor Telemetry Logging (PDR, Delay, Jitter, Throughput, AODV Overhead)
 */

#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/mobility-module.h"
#include "ns3/wifi-module.h"
#include "ns3/internet-module.h"
#include "ns3/aodv-module.h"
#include "ns3/applications-module.h"
#include "ns3/flow-monitor-module.h"

#include <iostream>
#include <fstream>
#include <iomanip>
#include <vector>
#include <string>
#include <cmath>

using namespace ns3;

NS_LOG_COMPONENT_DEFINE("FanetSwarm20Pilot");

struct FlowResult {
    uint32_t flowId;
    std::string flowType; // "Intra-Cluster" or "Inter-Cluster"
    std::string srcIp;
    std::string dstIp;
    uint32_t srcNode;
    uint32_t dstNode;
    uint32_t txPackets;
    uint32_t rxPackets;
    uint32_t lostPackets;
    double pdr;
    double meanDelayMs;
    double meanJitterMs;
    double throughputKbps;
    double goodputKbps;
};

int main(int argc, char* argv[])
{
    CommandLine cmd(__FILE__);
    std::string traceFile = "outputs/phase5_gate2_swarm20/mobility_swarm20_seed1001.trace";
    std::string flowmonXml = "outputs/phase5_gate2_swarm20/flowmon_swarm20_seed1001.xml";
    std::string csvSummary = "outputs/phase5_gate2_swarm20/metrics_summary_seed1001.csv";
    uint32_t seed = 1001;
    double simTime = 300.0;
    double warmUp = 5.0;
    double warmDown = 5.0;
    uint32_t packetSize = 256; // bytes payload
    double packetInterval = 0.1; // 10 Hz
    bool staggerApps = true;

    cmd.AddValue("traceFile", "Path to NS-2 mobility trace file", traceFile);
    cmd.AddValue("flowmonXml", "Output FlowMonitor XML file", flowmonXml);
    cmd.AddValue("csvSummary", "Output summary CSV metrics file", csvSummary);
    cmd.AddValue("seed", "Random seed", seed);
    cmd.AddValue("simTime", "Simulation duration in seconds", simTime);
    cmd.AddValue("staggerApps", "Stagger application start/stop times (0.05s per flow)", staggerApps);
    cmd.Parse(argc, argv);

    std::cout << "========================================================================\n";
    std::cout << "  PHASE 5 GATE 2A: 20-NODE FANET FEASIBILITY PILOT SIMULATION\n";
    std::cout << "========================================================================\n";
    std::cout << "  [Config] Seed           : " << seed << "\n";
    std::cout << "  [Config] Trace File     : " << traceFile << "\n";
    std::cout << "  [Config] Nodes          : 20 (Group 1: 0-9, Group 2: 10-19)\n";
    std::cout << "  [Config] Sim Duration   : " << simTime << " s (Warm-up: " << warmUp << "s, Active: " << (simTime - warmUp - warmDown) << "s)\n";
    std::cout << "  [Config] Radio Standard : IEEE 802.11p (10 MHz, 5.890 GHz, 21 dBm, QPSK 1/2)\n";
    std::cout << "  [Config] Routing        : AODV Multi-Hop Routing\n";
    std::cout << "  [Config] Traffic        : 12 Unicast Flows (8 Intra-Cluster, 4 Inter-Cluster)\n";
    std::cout << "  [Config] Stagger Apps   : " << (staggerApps ? "YES (50 ms offset per flow)" : "NO") << "\n";
    std::cout << "========================================================================\n\n";

    // Set global deterministic seed
    RngSeedManager::SetSeed(seed);
    RngSeedManager::SetRun(1);

    // 1. Create 20 UAV Nodes
    std::cout << "[Step 1] Creating 20 UAV Nodes..." << std::endl;
    NodeContainer nodes;
    nodes.Create(20);

    // 2. Install Mobility from NS-2 Trace
    std::cout << "[Step 2] Loading RPGM-GM Mobility Trace (" << traceFile << ")..." << std::endl;
    Ns2MobilityHelper ns2Mobility = Ns2MobilityHelper(traceFile);
    ns2Mobility.Install(nodes.Begin(), nodes.End());
    std::cout << "  [OK] Installed mobility on all 20 nodes.\n";

    // 3. Configure IEEE 802.11p Physical & MAC Layers
    std::cout << "[Step 3] Configuring IEEE 802.11p OCB Wireless Channel & PHY..." << std::endl;
    YansWifiChannelHelper wifiChannel;
    wifiChannel.SetPropagationDelay("ns3::ConstantSpeedPropagationDelayModel");

    // Friis Path Loss at 5.890 GHz
    wifiChannel.AddPropagationLoss("ns3::FriisPropagationLossModel",
                                  "Frequency", DoubleValue(5.890e9));

    // Nakagami-m Fast Fading (m = 1.5)
    wifiChannel.AddPropagationLoss("ns3::NakagamiPropagationLossModel",
                                  "m0", DoubleValue(1.5),
                                  "m1", DoubleValue(1.5),
                                  "m2", DoubleValue(1.5));

    Ptr<YansWifiChannel> channel = wifiChannel.Create();

    YansWifiPhyHelper wifiPhy;
    wifiPhy.SetChannel(channel);
    wifiPhy.Set("TxPowerStart", DoubleValue(21.0));
    wifiPhy.Set("TxPowerEnd", DoubleValue(21.0));
    wifiPhy.Set("ChannelSettings", StringValue("{178, 10, BAND_5GHZ, 0}"));

    WifiMacHelper wifiMac;
    wifiMac.SetType("ns3::AdhocWifiMac");

    WifiHelper wifi;
    wifi.SetStandard(WIFI_STANDARD_80211p);
    wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager",
                                 "DataMode", StringValue("OfdmRate6MbpsBW10MHz"),
                                 "ControlMode", StringValue("OfdmRate6MbpsBW10MHz"));

    NetDeviceContainer devices = wifi.Install(wifiPhy, wifiMac, nodes);

    // Assign explicit random streams
    int64_t streamBase = 1000 + seed * 10;
    channel->AssignStreams(streamBase + 1);
    std::cout << "  [OK] Assigned radio propagation streams (Base: " << (streamBase + 1) << ").\n";

    // 4. Install Internet Stack with AODV Routing
    std::cout << "[Step 4] Installing Internet Stack with AODV Multi-Hop Routing..." << std::endl;
    AodvHelper aodv;
    aodv.Set("RreqRetries", UintegerValue(2));
    aodv.Set("RreqRateLimit", UintegerValue(10));
    aodv.Set("ActiveRouteTimeout", TimeValue(Seconds(3.0)));
    aodv.Set("HelloInterval", TimeValue(Seconds(1.0)));
    aodv.Set("AllowedHelloLoss", UintegerValue(2));
    InternetStackHelper internet;
    internet.SetRoutingHelper(aodv);
    internet.Install(nodes);

    aodv.AssignStreams(nodes, streamBase + 20);

    Ipv4AddressHelper ipv4;
    ipv4.SetBase("10.1.1.0", "255.255.255.0");
    Ipv4InterfaceContainer interfaces = ipv4.Assign(devices);
    std::cout << "  [OK] Assigned 10.1.1.0/24 subnet to all 20 nodes.\n";

    // 5. Install Application Traffic: 12 Unicast Flows
    std::cout << "[Step 5] Installing 12 Unicast Telemetry Flows..." << std::endl;
    
    struct FlowDef {
        uint32_t src;
        uint32_t dst;
        std::string type;
        uint16_t port;
    };

    std::vector<FlowDef> flowDefs = {
        // Group 1 Intra-Cluster Flows (Member -> Cluster Leader Node 0)
        {1, 0, "Intra-Cluster", 9001},
        {3, 0, "Intra-Cluster", 9002},
        {5, 0, "Intra-Cluster", 9003},
        {7, 0, "Intra-Cluster", 9004},

        // Group 2 Intra-Cluster Flows (Member -> Cluster Leader Node 10)
        {11, 10, "Intra-Cluster", 9005},
        {13, 10, "Intra-Cluster", 9006},
        {15, 10, "Intra-Cluster", 9007},
        {17, 10, "Intra-Cluster", 9008},

        // Inter-Cluster Multi-Hop Flows (Between Sub-Swarm 1 and Sub-Swarm 2)
        {0, 10, "Inter-Cluster", 9009},   // Leader-to-Leader
        {10, 0, "Inter-Cluster", 9010},   // Leader-to-Leader reverse
        {2, 12, "Inter-Cluster", 9011},   // Member-to-Member cross-swarm
        {18, 8, "Inter-Cluster", 9012}    // Member-to-Member cross-swarm
    };

    double activeStartTime = warmUp;
    double activeStopTime = simTime - warmDown;
    uint32_t maxPacketsPerFlow = static_cast<uint32_t>((activeStopTime - activeStartTime) / packetInterval);

    ApplicationContainer serverApps;
    ApplicationContainer clientApps;

    for (size_t i = 0; i < flowDefs.size(); ++i)
    {
        const auto& fd = flowDefs[i];
        double flowStart = activeStartTime + (staggerApps ? i * 0.05 : 0.0);
        double flowStop = activeStopTime + (staggerApps ? i * 0.05 : 0.0);

        // Install PacketSink on destination node
        PacketSinkHelper sinkHelper("ns3::UdpSocketFactory",
                                    InetSocketAddress(Ipv4Address::GetAny(), fd.port));
        ApplicationContainer sApp = sinkHelper.Install(nodes.Get(fd.dst));
        sApp.Start(Seconds(flowStart - 0.5));
        sApp.Stop(Seconds(flowStop + 1.0));
        serverApps.Add(sApp);

        // Install UdpClient on source node
        UdpClientHelper clientHelper(interfaces.GetAddress(fd.dst), fd.port);
        clientHelper.SetAttribute("MaxPackets", UintegerValue(maxPacketsPerFlow));
        clientHelper.SetAttribute("Interval", TimeValue(Seconds(packetInterval)));
        clientHelper.SetAttribute("PacketSize", UintegerValue(packetSize));

        ApplicationContainer cApp = clientHelper.Install(nodes.Get(fd.src));
        cApp.Start(Seconds(flowStart));
        cApp.Stop(Seconds(flowStop));
        clientApps.Add(cApp);
    }

    std::cout << "  [OK] Configured 12 CBR UDP telemetry flows (" << maxPacketsPerFlow 
              << " pkts/flow, total offered = " << (maxPacketsPerFlow * 12) << " pkts).\n";

    // 6. Install FlowMonitor
    std::cout << "[Step 6] Installing FlowMonitor Engine..." << std::endl;
    FlowMonitorHelper flowmonHelper;
    Ptr<FlowMonitor> monitor = flowmonHelper.InstallAll();

    // 7. Run Simulation
    std::cout << "[Step 7] Executing Discrete-Event Simulation (" << simTime << " s)..." << std::endl;
    Simulator::Stop(Seconds(simTime));
    Simulator::Run();

    // 8. Extract Performance Metrics
    std::cout << "[Step 8] Extracting FlowMonitor QoS Metrics..." << std::endl;
    monitor->CheckForLostPackets();
    monitor->SerializeToXmlFile(flowmonXml, true, true);
    std::cout << "  [OK] Saved FlowMonitor XML: " << flowmonXml << "\n";

    Ptr<Ipv4FlowClassifier> classifier = DynamicCast<Ipv4FlowClassifier>(flowmonHelper.GetClassifier());
    FlowMonitor::FlowStatsContainer stats = monitor->GetFlowStats();

    std::vector<FlowResult> results;
    uint32_t totalUdpTx = 0;
    uint32_t totalUdpRx = 0;
    uint32_t totalUdpLost = 0;

    uint32_t totalAodvTx = 0;
    uint32_t totalAodvRx = 0;
    uint32_t totalAodvLost = 0;

    for (const auto& entry : stats)
    {
        Ipv4FlowClassifier::FiveTuple t = classifier->FindFlow(entry.first);

        // Check if this flow corresponds to one of our UDP data flows
        bool isDataFlow = false;
        std::string fType = "Other";
        uint32_t sNode = 0;
        uint32_t dNode = 0;

        for (const auto& fd : flowDefs)
        {
            if (t.destinationPort == fd.port &&
                t.sourceAddress == interfaces.GetAddress(fd.src) &&
                t.destinationAddress == interfaces.GetAddress(fd.dst))
            {
                isDataFlow = true;
                fType = fd.type;
                sNode = fd.src;
                dNode = fd.dst;
                break;
            }
        }

        if (isDataFlow)
        {
            FlowResult fr;
            fr.flowId = entry.first;
            fr.flowType = fType;
            std::ostringstream sIp, dIp;
            t.sourceAddress.Print(sIp);
            t.destinationAddress.Print(dIp);
            fr.srcIp = sIp.str();
            fr.dstIp = dIp.str();
            fr.srcNode = sNode;
            fr.dstNode = dNode;
            fr.txPackets = entry.second.txPackets;
            fr.rxPackets = entry.second.rxPackets;
            fr.lostPackets = entry.second.lostPackets;
            fr.pdr = (fr.txPackets > 0) ? (static_cast<double>(fr.rxPackets) / fr.txPackets * 100.0) : 0.0;
            fr.meanDelayMs = (fr.rxPackets > 0) ? (entry.second.delaySum.GetSeconds() / fr.rxPackets * 1000.0) : 0.0;
            fr.meanJitterMs = (fr.rxPackets > 1) ? (entry.second.jitterSum.GetSeconds() / (fr.rxPackets - 1) * 1000.0) : 0.0;
            double durationActive = activeStopTime - activeStartTime;
            fr.throughputKbps = (durationActive > 0) ? (entry.second.rxBytes * 8.0 / durationActive / 1000.0) : 0.0;
            // Goodput: payload bytes only
            fr.goodputKbps = (durationActive > 0) ? (fr.rxPackets * packetSize * 8.0 / durationActive / 1000.0) : 0.0;

            results.push_back(fr);
            totalUdpTx += fr.txPackets;
            totalUdpRx += fr.rxPackets;
            totalUdpLost += fr.lostPackets;
        }
        else if (t.destinationPort == 654 || t.protocol == 17) // AODV routing control
        {
            totalAodvTx += entry.second.txPackets;
            totalAodvRx += entry.second.rxPackets;
            totalAodvLost += entry.second.lostPackets;
        }
    }

    // Write Summary CSV
    std::ofstream csv(csvSummary);
    csv << "flow_id,flow_type,src_node,dst_node,src_ip,dst_ip,tx_packets,rx_packets,lost_packets,pdr_pct,mean_delay_ms,mean_jitter_ms,throughput_kbps,goodput_kbps\n";
    for (const auto& r : results)
    {
        csv << r.flowId << ","
            << r.flowType << ","
            << r.srcNode << ","
            << r.dstNode << ","
            << r.srcIp << ","
            << r.dstIp << ","
            << r.txPackets << ","
            << r.rxPackets << ","
            << r.lostPackets << ","
            << std::fixed << std::setprecision(2) << r.pdr << ","
            << std::setprecision(3) << r.meanDelayMs << ","
            << std::setprecision(3) << r.meanJitterMs << ","
            << std::setprecision(2) << r.throughputKbps << ","
            << std::setprecision(2) << r.goodputKbps << "\n";
    }
    csv.close();
    std::cout << "  [OK] Saved Performance Metrics CSV: " << csvSummary << "\n";

    double aggregatePdr = (totalUdpTx > 0) ? (static_cast<double>(totalUdpRx) / totalUdpTx * 100.0) : 0.0;
    std::cout << "\n========================================================================\n";
    std::cout << "  SIMULATION PILOT EXECUTION SUMMARY\n";
    std::cout << "========================================================================\n";
    std::cout << "  Total Data Flows Tracked : " << results.size() << " / 12\n";
    std::cout << "  Total Data Packets Tx    : " << totalUdpTx << "\n";
    std::cout << "  Total Data Packets Rx    : " << totalUdpRx << "\n";
    std::cout << "  Total Data Packets Lost  : " << totalUdpLost << "\n";
    std::cout << "  Aggregate Data PDR       : " << std::fixed << std::setprecision(2) << aggregatePdr << " %\n";
    std::cout << "  AODV Control Packets Tx  : " << totalAodvTx << "\n";
    std::cout << "  AODV Control Packets Rx  : " << totalAodvRx << "\n";
    std::cout << "  Routing Overhead Ratio   : " << std::fixed << std::setprecision(4) 
              << ((totalUdpRx > 0) ? (static_cast<double>(totalAodvTx) / totalUdpRx) : 0.0) << " (AODV Tx / Data Rx)\n";
    std::cout << "========================================================================\n\n";

    Simulator::Destroy();
    return 0;
}
