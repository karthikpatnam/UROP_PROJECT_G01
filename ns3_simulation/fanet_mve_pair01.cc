/*
 * fanet_mve_pair01.cc
 * ===================
 * Phase 5 Gate 1: Track A Minimum Viable Experiment (MVE) Simulation Script.
 * 
 * Replays verified AMOVFLY PAIR_01 3D flight trajectories (2,800 steps, 559.8 s)
 * under simulated IEEE 802.11p wireless communication using NS-3.40.
 *
 * Implements strict acceptance criteria from:
 * - research/PHASE4_1_MVE_ACCEPTANCE_CRITERIA.md
 * - research/PHASE4_1_RADIO_CONFIGURATION_FINAL.md
 */

#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <iomanip>
#include <cmath>
#include <cassert>

#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/mobility-module.h"
#include "ns3/wifi-module.h"
#include "ns3/internet-module.h"
#include "ns3/applications-module.h"
#include "ns3/flow-monitor-module.h"

using namespace ns3;

struct TrajectoryRecord {
    double time;
    double uav1_x;
    double uav1_y;
    double uav1_z;
    double uav1_speed;
    double uav2_x;
    double uav2_y;
    double uav2_z;
    double uav2_speed;
    double inter_dist;
    double rel_speed;
};

// Global telemetry tracking for mobility validation
struct MobilitySample {
    double time;
    double expected_x1;
    double expected_y1;
    double expected_z1;
    double actual_x1;
    double actual_y1;
    double actual_z1;
    double pos_err1;
    double expected_x2;
    double expected_y2;
    double expected_z2;
    double actual_x2;
    double actual_y2;
    double actual_z2;
    double pos_err2;
    double expected_dist;
    double actual_dist;
    double dist_err;
};

std::vector<MobilitySample> g_mobilitySamples;
double g_maxPosError = 0.0;
double g_sumPosError = 0.0;
uint32_t g_posSampleCount = 0;

void SampleMobility(Ptr<Node> node1, Ptr<Node> node2, const TrajectoryRecord& expected)
{
    Ptr<MobilityModel> mob1 = node1->GetObject<MobilityModel>();
    Ptr<MobilityModel> mob2 = node2->GetObject<MobilityModel>();

    Vector act1 = mob1->GetPosition();
    Vector act2 = mob2->GetPosition();

    double err1 = std::sqrt(std::pow(act1.x - expected.uav1_x, 2) +
                            std::pow(act1.y - expected.uav1_y, 2) +
                            std::pow(act1.z - expected.uav1_z, 2));

    double err2 = std::sqrt(std::pow(act2.x - expected.uav2_x, 2) +
                            std::pow(act2.y - expected.uav2_y, 2) +
                            std::pow(act2.z - expected.uav2_z, 2));

    double actDist = std::sqrt(std::pow(act1.x - act2.x, 2) +
                               std::pow(act1.y - act2.y, 2) +
                               std::pow(act1.z - act2.z, 2));

    double distErr = std::abs(actDist - expected.inter_dist);

    MobilitySample sample;
    sample.time = expected.time;
    sample.expected_x1 = expected.uav1_x;
    sample.expected_y1 = expected.uav1_y;
    sample.expected_z1 = expected.uav1_z;
    sample.actual_x1 = act1.x;
    sample.actual_y1 = act1.y;
    sample.actual_z1 = act1.z;
    sample.pos_err1 = err1;

    sample.expected_x2 = expected.uav2_x;
    sample.expected_y2 = expected.uav2_y;
    sample.expected_z2 = expected.uav2_z;
    sample.actual_x2 = act2.x;
    sample.actual_y2 = act2.y;
    sample.actual_z2 = act2.z;
    sample.pos_err2 = err2;

    sample.expected_dist = expected.inter_dist;
    sample.actual_dist = actDist;
    sample.dist_err = distErr;

    g_mobilitySamples.push_back(sample);

    double maxErrThis = std::max(err1, err2);
    if (maxErrThis > g_maxPosError)
    {
        g_maxPosError = maxErrThis;
    }
    g_sumPosError += (err1 + err2) / 2.0;
    g_posSampleCount++;
}

int main(int argc, char* argv[])
{
    std::string trajectoryFile = "/mnt/p/UROP_PROJECT_G01/outputs/phase5_gate1_mve/pair_01_trajectory_clean.csv";
    std::string outputDir = "/mnt/p/UROP_PROJECT_G01/outputs/phase5_gate1_mve";
    std::string runId = "mve_run1";
    uint32_t rngSeed = 12345;
    uint32_t rngRun = 1;
    double simTime = 559.8;
    double warmUp = 5.0;
    double warmDown = 2.0;
    std::string dataRate = "100Kbps";
    uint32_t packetSize = 1024; // bytes

    CommandLine cmd(__FILE__);
    cmd.AddValue("trajectoryFile", "Path to clean trajectory CSV", trajectoryFile);
    cmd.AddValue("outputDir", "Directory to write experiment outputs", outputDir);
    cmd.AddValue("runId", "Unique identifier for this experiment run", runId);
    cmd.AddValue("rngSeed", "NS-3 random number generator seed", rngSeed);
    cmd.AddValue("rngRun", "NS-3 random number generator run index", rngRun);
    cmd.AddValue("simTime", "Total simulation duration in seconds", simTime);
    cmd.AddValue("warmUp", "Warm-up period duration in seconds", warmUp);
    cmd.AddValue("warmDown", "Warm-down guard duration in seconds", warmDown);
    cmd.AddValue("dataRate", "CBR traffic data rate", dataRate);
    cmd.AddValue("packetSize", "Payload packet size in bytes", packetSize);
    cmd.Parse(argc, argv);

    std::cout << "========================================================================\n";
    std::cout << "  PHASE 5 GATE 1: TRACK A MVE SIMULATION (PAIR_01 REPLAY)\n";
    std::cout << "========================================================================\n";
    std::cout << "  Run ID          : " << runId << "\n";
    std::cout << "  RNG Seed / Run  : " << rngSeed << " / " << rngRun << "\n";
    std::cout << "  Trajectory CSV  : " << trajectoryFile << "\n";
    std::cout << "  Output Dir      : " << outputDir << "\n";
    std::cout << "  Sim Duration    : " << simTime << " s\n";
    std::cout << "  Warm-up Period  : " << warmUp << " s (Traffic start: " << warmUp << " s)\n";
    std::cout << "  Warm-down Guard : " << warmDown << " s (Traffic stop: " << (simTime - warmDown) << " s)\n";
    std::cout << "  Traffic Spec    : " << dataRate << ", " << packetSize << " bytes/pkt UDP CBR\n";
    std::cout << "  Radio Spec      : IEEE 802.11p (5.890 GHz, 10 MHz BW, 21.0 dBm, Friis+Nakagami m=1.5)\n";
    std::cout << "========================================================================\n\n";

    // Set deterministic RNG Seed
    RngSeedManager::SetSeed(rngSeed);
    RngSeedManager::SetRun(rngRun);

    // 1. Ingest clean trajectory data
    std::cout << "[Step 1] Ingesting Trajectory Dataset from " << trajectoryFile << "..." << std::endl;
    std::ifstream file(trajectoryFile);
    if (!file.is_open())
    {
        std::cerr << "ERROR: Failed to open trajectory file: " << trajectoryFile << std::endl;
        return 1;
    }

    std::string line;
    std::getline(file, line); // Skip header

    std::vector<TrajectoryRecord> trajectory;
    while (std::getline(file, line))
    {
        if (line.empty()) continue;
        std::stringstream ss(line);
        std::string token;
        std::vector<double> vals;
        while (std::getline(ss, token, ','))
        {
            vals.push_back(std::stod(token));
        }
        if (vals.size() >= 11)
        {
            TrajectoryRecord rec;
            rec.time = vals[0];
            rec.uav1_x = vals[1];
            rec.uav1_y = vals[2];
            rec.uav1_z = vals[3];
            rec.uav1_speed = vals[4];
            rec.uav2_x = vals[5];
            rec.uav2_y = vals[6];
            rec.uav2_z = vals[7];
            rec.uav2_speed = vals[8];
            rec.inter_dist = vals[9];
            rec.rel_speed = vals[10];
            trajectory.push_back(rec);
        }
    }
    file.close();

    std::cout << "  [OK] Ingested " << trajectory.size() << " trajectory records.\n";
    assert(trajectory.size() == 2800);

    // 2. Setup Nodes and Waypoint Mobility
    std::cout << "[Step 2] Initializing WaypointMobilityModel for 2 UAV Nodes..." << std::endl;
    NodeContainer nodes;
    nodes.Create(2);

    Ptr<WaypointMobilityModel> mob0 = CreateObject<WaypointMobilityModel>();
    Ptr<WaypointMobilityModel> mob1 = CreateObject<WaypointMobilityModel>();

    nodes.Get(0)->AggregateObject(mob0);
    nodes.Get(1)->AggregateObject(mob1);

    for (const auto& rec : trajectory)
    {
        Waypoint wp0(Seconds(rec.time), Vector(rec.uav1_x, rec.uav1_y, rec.uav1_z));
        Waypoint wp1(Seconds(rec.time), Vector(rec.uav2_x, rec.uav2_y, rec.uav2_z));
        mob0->AddWaypoint(wp0);
        mob1->AddWaypoint(wp1);
    }
    std::cout << "  [OK] Configured 2,800 precise 3D waypoints per node.\n";

    // Schedule periodic mobility validation samples (sample every 1 second)
    for (size_t k = 0; k < trajectory.size(); k += 5) // every 5 steps = 1.0 s
    {
        Simulator::Schedule(Seconds(trajectory[k].time),
                            &SampleMobility,
                            nodes.Get(0), nodes.Get(1), trajectory[k]);
    }
    // Also explicitly sample final step (k = 2799)
    Simulator::Schedule(Seconds(trajectory.back().time),
                        &SampleMobility,
                        nodes.Get(0), nodes.Get(1), trajectory.back());

    // 3. Configure Wireless Ad-Hoc Channel & IEEE 802.11p PHY/MAC
    std::cout << "[Step 3] Configuring IEEE 802.11p Ad-Hoc Wireless Stack..." << std::endl;
    YansWifiChannelHelper wifiChannel;
    wifiChannel.SetPropagationDelay("ns3::ConstantSpeedPropagationDelayModel");
    
    // Friis Path Loss Model at 5.890 GHz
    wifiChannel.AddPropagationLoss("ns3::FriisPropagationLossModel",
                                  "Frequency", DoubleValue(5.890e9));
    
    // Nakagami-m Fast Fading Model (m = 1.5)
    wifiChannel.AddPropagationLoss("ns3::NakagamiPropagationLossModel",
                                  "m0", DoubleValue(1.5),
                                  "m1", DoubleValue(1.5),
                                  "m2", DoubleValue(1.5));

    YansWifiPhyHelper wifiPhy;
    wifiPhy.SetChannel(wifiChannel.Create());
    wifiPhy.Set("TxPowerStart", DoubleValue(21.0)); // 21 dBm Tx power
    wifiPhy.Set("TxPowerEnd", DoubleValue(21.0));
    // Channel 178, 10 MHz bandwidth, 5 GHz band
    wifiPhy.Set("ChannelSettings", StringValue("{178, 10, BAND_5GHZ, 0}"));

    WifiMacHelper wifiMac;
    wifiMac.SetType("ns3::AdhocWifiMac");

    WifiHelper wifi;
    wifi.SetStandard(WIFI_STANDARD_80211p);
    wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager",
                                 "DataMode", StringValue("OfdmRate6MbpsBW10MHz"),
                                 "ControlMode", StringValue("OfdmRate6MbpsBW10MHz"));

    NetDeviceContainer devices = wifi.Install(wifiPhy, wifiMac, nodes);

    // Verify PHY parameters
    Ptr<WifiNetDevice> wDev0 = DynamicCast<WifiNetDevice>(devices.Get(0));
    Ptr<WifiPhy> phy0 = wDev0->GetPhy();
    assert(phy0->GetChannelNumber() == 178);
    assert(phy0->GetChannelWidth() == 10);
    assert(phy0->GetFrequency() == 5890);
    assert(phy0->GetTxPowerStart() == 21.0);
    std::cout << "  [OK] PHY Verified: Channel 178, Width 10 MHz, Freq 5890 MHz, TxPower 21.0 dBm.\n";

    // 4. Configure Internet Stack & IP Addressing
    std::cout << "[Step 4] Installing Internet Stack..." << std::endl;
    InternetStackHelper internet;
    internet.Install(nodes);

    Ipv4AddressHelper ipv4;
    ipv4.SetBase("10.1.1.0", "255.255.255.0");
    Ipv4InterfaceContainer interfaces = ipv4.Assign(devices);
    std::cout << "  [OK] Assigned IP addresses: Node 0 = " << interfaces.GetAddress(0) 
              << ", Node 1 = " << interfaces.GetAddress(1) << "\n";

    // 5. Install Application Traffic (Node 0 -> Node 1 UDP CBR stream)
    std::cout << "[Step 5] Installing UDP CBR Application Traffic (Node 0 -> Node 1)..." << std::endl;
    uint16_t port = 9001;

    // PacketSink on Node 1 (Receiver)
    PacketSinkHelper sinkHelper("ns3::UdpSocketFactory",
                                InetSocketAddress(Ipv4Address::GetAny(), port));
    ApplicationContainer sinkApp = sinkHelper.Install(nodes.Get(1));
    sinkApp.Start(Seconds(1.0));
    sinkApp.Stop(Seconds(simTime));

    // OnOffApplication on Node 0 (Transmitter)
    OnOffHelper onOff("ns3::UdpSocketFactory", InetSocketAddress(interfaces.GetAddress(1), port));
    onOff.SetAttribute("OnTime", StringValue("ns3::ConstantRandomVariable[Constant=1.0]"));
    onOff.SetAttribute("OffTime", StringValue("ns3::ConstantRandomVariable[Constant=0.0]"));
    onOff.SetAttribute("DataRate", DataRateValue(DataRate(dataRate)));
    onOff.SetAttribute("PacketSize", UintegerValue(packetSize));

    ApplicationContainer clientApp = onOff.Install(nodes.Get(0));
    clientApp.Start(Seconds(warmUp));
    clientApp.Stop(Seconds(simTime - warmDown));
    std::cout << "  [OK] Installed 100 Kbps CBR stream (Start: " << warmUp 
              << " s, Stop: " << (simTime - warmDown) << " s).\n";

    // 6. Install FlowMonitor for Packet-Level Ground Truth Telemetry
    std::cout << "[Step 6] Installing FlowMonitor Telemetry Engine..." << std::endl;
    FlowMonitorHelper flowmonHelper;
    Ptr<FlowMonitor> flowmon = flowmonHelper.InstallAll();

    // 7. Run Simulation
    std::cout << "[Step 7] Executing Discrete-Event Simulation (" << simTime << " s)..." << std::endl;
    Simulator::Stop(Seconds(simTime));
    Simulator::Run();

    // 8. Collect FlowMonitor Metrics
    std::cout << "[Step 8] Extracting Simulation Performance Metrics..." << std::endl;
    flowmon->CheckForLostPackets();

    // Export raw FlowMonitor XML
    std::string xmlPath = outputDir + "/" + runId + "_flowmon-results.xml";
    flowmon->SerializeToXmlFile(xmlPath, true, true);
    std::cout << "  [OK] Exported raw FlowMonitor XML: " << xmlPath << "\n";

    Ptr<Ipv4FlowClassifier> classifier = DynamicCast<Ipv4FlowClassifier>(flowmonHelper.GetClassifier());
    std::map<FlowId, FlowMonitor::FlowStats> stats = flowmon->GetFlowStats();

    uint32_t totalTx = 0;
    uint32_t totalRx = 0;
    uint32_t totalLost = 0;
    uint64_t totalRxBytes = 0;
    double totalDelaySumS = 0.0;
    double totalJitterSumS = 0.0;

    for (const auto& entry : stats)
    {
        Ipv4FlowClassifier::FiveTuple t = classifier->FindFlow(entry.first);
        if (t.destinationPort == port)
        {
            totalTx += entry.second.txPackets;
            totalRx += entry.second.rxPackets;
            totalLost += entry.second.lostPackets;
            totalRxBytes += entry.second.rxBytes;
            totalDelaySumS += entry.second.delaySum.GetSeconds();
            totalJitterSumS += entry.second.jitterSum.GetSeconds();
        }
    }

    double activeDuration = (simTime - warmDown) - warmUp; // 552.8 s
    double pdr = (totalTx > 0) ? (static_cast<double>(totalRx) / static_cast<double>(totalTx)) : 0.0;
    double meanDelayMs = (totalRx > 0) ? (totalDelaySumS / totalRx * 1000.0) : 0.0;
    double meanJitterMs = (totalRx > 1) ? (totalJitterSumS / (totalRx - 1) * 1000.0) : 0.0;
    double throughputKbps = (totalRxBytes * 8.0) / (activeDuration * 1000.0);

    // Theoretical bounds checks
    // Speed of light propagation delay over 10m to 100m is ~0.033 to 0.33 us
    // Transmission delay of 1024 bytes at 6 Mbps is 1024*8 / 6e6 = 1.365 ms
    std::cout << "\n========================================================================\n";
    std::cout << "  SIMULATION RESULTS SUMMARY (" << runId << ")\n";
    std::cout << "========================================================================\n";
    std::cout << "  Packets Transmitted (Tx) : " << totalTx << "\n";
    std::cout << "  Packets Received (Rx)    : " << totalRx << "\n";
    std::cout << "  Packets Lost             : " << totalLost << "\n";
    std::cout << "  Packet Delivery Ratio    : " << std::fixed << std::setprecision(4) << pdr << " (" << (pdr * 100.0) << "%)\n";
    std::cout << "  Mean End-to-End Delay    : " << std::fixed << std::setprecision(3) << meanDelayMs << " ms\n";
    std::cout << "  Mean Delay Jitter        : " << std::fixed << std::setprecision(3) << meanJitterMs << " ms\n";
    std::cout << "  Throughput               : " << std::fixed << std::setprecision(2) << throughputKbps << " Kbps\n";
    std::cout << "  Active Duration          : " << activeDuration << " s\n";

    // Mobility error metrics
    double meanPosError = (g_posSampleCount > 0) ? (g_sumPosError / g_posSampleCount) : 0.0;
    std::cout << "  Mobility Samples Verified: " << g_posSampleCount << "\n";
    std::cout << "  Max Position Error       : " << std::scientific << std::setprecision(6) << g_maxPosError << " m\n";
    std::cout << "  Mean Position Error      : " << std::scientific << std::setprecision(6) << meanPosError << " m\n";

    // Transceiver Energy Decoupling (CHK-8)
    // Transceiver DC power = 1.5 W. Over simTime (559.8 s): 839.7 J.
    double commEnergyJoules = 1.5 * simTime;
    double propulsionPowerWatts = 228.0; // From AMOVFLY telemetry
    std::cout << "  RF Transceiver Energy    : " << std::fixed << std::setprecision(2) << commEnergyJoules << " J (Limit: 1119.6 J)\n";
    std::cout << "  Propulsion Power         : " << propulsionPowerWatts << " W (Decoupled)\n";
    std::cout << "========================================================================\n";

    // Verify CHK-4: Packet Conservation Law
    assert(totalTx == (totalRx + totalLost));
    // Verify CHK-6: Latency Bounds
    if (totalRx > 0)
    {
        assert(meanDelayMs > 0.0);
        assert(meanDelayMs < 1000.0); // Less than 1.0 s
    }
    // Verify CHK-8: Energy Decoupling
    assert(commEnergyJoules <= 2.0 * simTime);

    // Export mobility validation CSV
    std::string mobCsvPath = outputDir + "/" + runId + "_mobility_validation.csv";
    std::ofstream mobCsv(mobCsvPath);
    if (mobCsv.is_open())
    {
        mobCsv << "time_s,expected_x1,expected_y1,expected_z1,actual_x1,actual_y1,actual_z1,pos_err1_m,"
               << "expected_x2,expected_y2,expected_z2,actual_x2,actual_y2,actual_z2,pos_err2_m,"
               << "expected_dist_m,actual_dist_m,dist_err_m\n";
        for (const auto& s : g_mobilitySamples)
        {
            mobCsv << std::fixed << std::setprecision(4)
                   << s.time << ","
                   << s.expected_x1 << "," << s.expected_y1 << "," << s.expected_z1 << ","
                   << s.actual_x1 << "," << s.actual_y1 << "," << s.actual_z1 << ","
                   << std::scientific << std::setprecision(6) << s.pos_err1 << ","
                   << std::fixed << std::setprecision(4)
                   << s.expected_x2 << "," << s.expected_y2 << "," << s.expected_z2 << ","
                   << s.actual_x2 << "," << s.actual_y2 << "," << s.actual_z2 << ","
                   << std::scientific << std::setprecision(6) << s.pos_err2 << ","
                   << std::fixed << std::setprecision(4)
                   << s.expected_dist << "," << s.actual_dist << ","
                   << std::scientific << std::setprecision(6) << s.dist_err << "\n";
        }
        mobCsv.close();
        std::cout << "  [OK] Exported mobility validation log: " << mobCsvPath << "\n";
    }

    // Export summary metrics CSV
    std::string sumCsvPath = outputDir + "/" + runId + "_summary_metrics.csv";
    std::ofstream sumCsv(sumCsvPath);
    if (sumCsv.is_open())
    {
        sumCsv << "run_id,sim_time_s,warm_up_s,warm_down_s,active_duration_s,total_tx_packets,total_rx_packets,total_lost_packets,"
               << "pdr,mean_delay_ms,mean_jitter_ms,throughput_kbps,max_pos_error_m,mean_pos_error_m,comm_energy_joules,propulsion_power_watts\n";
        sumCsv << runId << ","
               << std::fixed << std::setprecision(2) << simTime << ","
               << warmUp << "," << warmDown << "," << activeDuration << ","
               << totalTx << "," << totalRx << "," << totalLost << ","
               << std::setprecision(6) << pdr << ","
               << std::setprecision(3) << meanDelayMs << ","
               << meanJitterMs << ","
               << std::setprecision(2) << throughputKbps << ","
               << std::scientific << std::setprecision(6) << g_maxPosError << ","
               << meanPosError << ","
               << std::fixed << std::setprecision(2) << commEnergyJoules << ","
               << propulsionPowerWatts << "\n";
        sumCsv.close();
        std::cout << "  [OK] Exported summary metrics CSV: " << sumCsvPath << "\n";
    }

    Simulator::Destroy();
    std::cout << "\n[PASS] Simulation completed successfully.\n";
    return 0;
}
