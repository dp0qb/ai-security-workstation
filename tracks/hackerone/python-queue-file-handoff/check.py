"""Benign log handoff for normal shutdown, with fixed IDs and independent readers."""
import json,logging,logging.handlers,multiprocessing as mp
from pathlib import Path
import sys,time

def produce(queue,name):
    logger=logging.getLogger("owned-fixture."+name)
    logger.setLevel(logging.DEBUG)
    logger.propagate=False
    logger.addHandler(logging.handlers.QueueHandler(queue))
    logger.info("%s:diagnostic",name)
    for i in range(1,4):
        logger.warning("%s:%d",name,i)

class ObservedQueueListener(logging.handlers.QueueListener):
    def __init__(self,queue,handler):
        super().__init__(queue,handler,respect_handler_level=True)
        self.received=[]
    def handle(self,record):
        self.received.append(record.getMessage())
        return super().handle(record)

def main(dest):
    c=mp.get_context("spawn")
    q=c.Queue()
    handler=logging.FileHandler(dest,encoding="utf-8")
    handler.setLevel(logging.WARNING)
    handler.setFormatter(logging.Formatter("%(levelname)s|%(message)s"))
    listener=ObservedQueueListener(q,handler)
    workers=[c.Process(target=produce,args=(q,key)) for key in ("alpha","beta")]
    start=time.perf_counter()
    listener.start()
    try:
        for worker in workers: worker.start()
        for worker in workers:
            worker.join(5)
            if worker.is_alive():
                worker.terminate()
                worker.join(2)
                raise RuntimeError("owned producer timed out")
        assert [w.exitcode for w in workers]==[0,0]
    finally:
        listener.stop()
        handler.close()
        q.close()
        q.join_thread()
    print(json.dumps(dict(python=sys.version.split()[0],producer_exits=[w.exitcode for w in workers],start_method=c.get_start_method(),received=listener.received,handler_closed=handler.stream is None,elapsed_seconds=round(time.perf_counter()-start,6)),indent=2))

if __name__=="__main__":
    main(Path(sys.argv[1]))
