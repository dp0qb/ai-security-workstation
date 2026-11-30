from importlib.metadata import version
import json
from pathlib import Path
import time
import click
from click.testing import CliRunner

calls=[]
@click.group()
def app():
    pass

@app.command()
@click.option("--batch-size",type=click.IntRange(1,8),default=3,envvar="OWNED_FIXTURE_BATCH_SIZE")
@click.pass_context
def preview(ctx,batch_size):
    calls.append(batch_size)
    click.echo(json.dumps({"value":batch_size,
        "source":ctx.get_parameter_source("batch_size").name,
        "type":type(batch_size).__name__}))

def case(args,env,mapping):
    calls.clear()
    c=CliRunner().invoke(app,["preview",*args],env={"OWNED_FIXTURE_BATCH_SIZE":env},default_map=mapping)
    event={"exit":c.exit_code}
    if c.exit_code==0:
        assert len(calls)==1
        event.update(json.loads(c.stdout))
        assert event["value"]==calls[0]
    else:
        assert not c.stdout and "Invalid value" in c.stderr and "--batch-size" in c.stderr
        event["handler_calls"]=len(calls)
    return event
M={"preview":{"batch_size":"5"}}
tests={
    "all_sources":(["--batch-size","6"],"4",M),
    "no_arg":([],"4",M),
    "no_env":([],None,M),
    "only_code":([],None,{"batch_size":5}),  # group default does not map directly to child
    "same_as_default":(["--batch-size","3"],"4",M),
    "env_invalid":([],"not-an-integer",M),
}
expected=json.loads(Path("expected.json").read_text())
start=time.monotonic()
seen={k:case(*v) for k,v in tests.items()}
assert seen==expected,(seen,expected)
print(json.dumps({"click":version("click"),"matches":len(seen),"seconds":round(time.monotonic()-start,6),"cases":seen},indent=2))
