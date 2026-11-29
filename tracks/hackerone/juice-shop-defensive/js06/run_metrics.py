import subprocess, resource, time, pathlib
t=time.monotonic()
run=subprocess.run(['node','--experimental-vm-modules','--test','route.test.mjs'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
metrics=f'node_exit={run.returncode} wall_s={time.monotonic()-t:.6f} child_peak_rss_kib={resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss}\n'
pathlib.Path('test-output.txt').write_bytes(run.stdout)
pathlib.Path('metrics.txt').write_text(metrics)
print(run.stdout.decode(),metrics,sep='')
raise SystemExit(run.returncode)
