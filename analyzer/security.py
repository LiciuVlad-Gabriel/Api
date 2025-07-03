import os
import subprocess
import time


REPORTS_DIR = os.path.join(os.getcwd(), "reports")


async def do_scan(url: str, depth: int, report_id: str):
    report_path = os.path.join(REPORTS_DIR, f"{report_id}.html")
    try:
        zap.core.delete_all_alerts()
        zap.core.new_session(name="scan-" + report_id, overwrite=True)
        print("scan-" + report_id)
        # 1) Configure spider depth
        zap.spider.set_option_max_depth(depth)
        zap.context.exclude_from_context(
            "default",
            ".*\\.(png|jpg|jpeg|gif|svg|ico|woff|woff2|ttf|eot|mp4|webm|m4v|avi|pdf|webp).*",
        )
        # zap.core.set_option_max_response_body_size_in_bytes(104857600)

        # 2) (Optional) limit active-scan duration to 5 minutes
        # zap.ascan.set_option_max_scan_duration_in_mins(5)
        # 2) Start the spider
        spider_id = zap.spider.scan(url)
        print(f"[{report_id}] Spider started (ID {spider_id})")

        # 3) Wait for the spider to finish
        while int(zap.spider.status(spider_id)) < 100:
            print(f"[{report_id}] Spider progress: {zap.spider.status(spider_id)}%")
            await asyncio.sleep(1)

        print(f"[{report_id}] Spider completed, starting Active Scan")

        # 4) (Optional) throttle the Active Scan
        # zap.ascan.set_option_max_scan_duration_in_mins(5)
        # zap.ascan.set_option_target_params_injectable(True)
        zap.ascan.set_option_prompt_to_clear_finished_scans(False)
        # 5) Start active scan
        scan_id = zap.ascan.scan(url, recurse=True)

        print(f"[{report_id}] Active scan started (ID {scan_id})")

        # 6) Poll the scan status
        start = time.time()
        while int(zap.ascan.status(scan_id)) < 100:
            if time.time() - start > 300:
                print(f"[{report_id}] Scan timed out at {zap.ascan.status(scan_id)}%")
                break
            print(f"[{report_id}] Scan progress: {zap.ascan.status(scan_id)}%")
            await asyncio.sleep(5)

        # 7) Save the HTML report
        html = zap.core.htmlreport()
        print(f"[{report_id}] Writing report ({len(html)} bytes) to {report_path}")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(html)
    except Exception as e:
        print(f"[{report_id}] Error during scan: {e}")


async def fast_scan_wapidi(url: str, depth: int, report_id: str):
    # ensure the reports folder exists
    severity_map = {
        "Command execution": "critical",
        "Blind SQL Injection": "critical",
        "SQL Injection": "critical",
        "Server Side Request Forgery": "critical",
        "Cross Site Scripting": "critical",
        "Internal Server Error": "high",
        "Resource consumption": "high",
        "Open Redirect": "high",
        "Cross Site Request Forgery": "medium",
        "CRLF Injection": "medium",
        "Weak credentials": "medium",
        "Htaccess Bypass": "medium",
        "Content Security Policy Configuration": "low",
        "HttpOnly Flag cookie": "low",
        "Secure Flag cookie": "low",
        "Backup file": "low",
        "Potentially dangerous file": "low",
        "Fingerprint web technology": "informational",
    }
    os.makedirs(REPORTS_DIR, exist_ok=True)
    report_path = os.path.join(REPORTS_DIR, f"{report_id}.json")
    try:
        result = subprocess.run(
            [
                "timeout",
                "620s",
                "wapiti",
                "-u",
                url,
                "--max-scan-time",
                "600",
                "-S",
                "aggressive",
                "--max-files-per-dir",
                "50",
                "--format",
                "json",
                "-o",
                report_path,
            ],
            capture_output=True,
            text=True,
            check=True,  # ridică excepție dacă comanda eșuează
        )
        print(f"Wapiti scan completed: {report_path}")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error during Wapiti scan: {e.stderr}")
        # Scrie un fișier fallback cu eroarea
        with open(report_path, "w") as f:
            f.write("Wapiti scan failed.\n")
            f.write(e.stderr or "Unknown error.")
