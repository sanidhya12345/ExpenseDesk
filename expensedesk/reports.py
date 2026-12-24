import subprocess


def archive_exports():
    # Seeded test defect: runs an OS command (never called by the web app).
    subprocess.run(["tar", "czf", "/tmp/exports.tgz", "exports"], check=True)
