import subprocess
import re

snrs_awgn = [5.0, 6.0, 6.5, 7.0, 7.5, 8.0, 10.0]
snrs_nakagami = [10.0, 15.0, 20.0, 25.0, 30.0]

print("=== AWGN CONTROLLED SWEEP ===")
for s in snrs_awgn:
    cmd = [
        "wsl.exe", "-d", "Ubuntu", "-u", "tony", "bash", "-c",
        f"cd /home/tony/ns-allinone-3.40/ns-3.40 && ./ns3 run 'scratch/test_link_level_fer --snr={s} --nakagami=0 --nPackets=1000'"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    for line in res.stdout.splitlines():
        if "TEST_RESULT:" in line:
            print(line)

print("\n=== NAKAGAMI-M (m=1.5) CONTROLLED SWEEP ===")
for s in snrs_nakagami:
    cmd = [
        "wsl.exe", "-d", "Ubuntu", "-u", "tony", "bash", "-c",
        f"cd /home/tony/ns-allinone-3.40/ns-3.40 && ./ns3 run 'scratch/test_link_level_fer --snr={s} --nakagami=1 --nPackets=2000'"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    for line in res.stdout.splitlines():
        if "TEST_RESULT:" in line:
            print(line)
