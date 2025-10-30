from stem.control import Controller, EventType
from datetime import datetime
import csv
import time

csv_path = "tor_data.csv"

def get_relay_info(controller, fingerprint):
    desc = controller.get_network_status(fingerprint)
    return desc.address, desc.bandwidth

def log_circuit_event(event):
    if event.status != "BUILT" or len(event.path) < 3:
        return
    try:
        guard_fp = event.path[0][0]
        middle_fp = event.path[1][0]
        exit_fp = event.path[2][0]

        guard_ip, guard_bw = get_relay_info(controller, guard_fp)
        middle_ip, middle_bw = get_relay_info(controller, middle_fp)
        exit_ip, exit_bw = get_relay_info(controller, exit_fp)

        with open(csv_path, "a", newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.utcnow().isoformat(), event.id,
                guard_fp, guard_ip, guard_bw,
                middle_fp, middle_ip, middle_bw,
                exit_fp, exit_ip, exit_bw
            ])
    except:
        pass

with Controller.from_port(port=9051) as controller:
    controller.authenticate()

    # Write header once
    try:
        with open(csv_path, "x", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp", "circuit_id",
                "guard_fingerprint", "guard_ip", "guard_weight",
                "middle_fingerprint", "middle_ip", "middle_weight",
                "exit_fingerprint", "exit_ip", "exit_weight"
            ])
    except FileExistsError:
        pass

    controller.add_event_listener(log_circuit_event, EventType.CIRC)
    print(" Listening for circuits in real-time... Press Ctrl+C to stop.")
    while True:
        time.sleep(60)
