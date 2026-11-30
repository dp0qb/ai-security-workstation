import json,os
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal
from unittest.mock import patch

from pydantic import BaseModel, Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict
from importlib.metadata import version

class Workers(BaseModel):
    timeout:int=30
    slots:int=Field(default=2, ge=1, le=8)

class KeepDefaults(BaseSettings):
    model_config=SettingsConfigDict(
        env_prefix="LOCAL_JOB_",env_nested_delimiter="__",
        nested_model_default_partial_update=True)
    job_label:str=Field(min_length=1)
    mode:Literal["dry","normal"]="dry"
    workers:Workers=Workers(timeout=50,slots=3)

class ReplaceDefaults(KeepDefaults):
    model_config=SettingsConfigDict(nested_model_default_partial_update=False)

def run(cls,env,env_file=None,**kw):
    ready=[]
    with patch.dict(os.environ,env,clear=True):
        try:
            cfg=cls(_env_file=env_file,**kw)
        except ValidationError as e:
            issues=[{"where":list(err["loc"]),"type":err["type"]} for err in e.errors(include_input=False)]
        else:
            issues=[]
            ready.append(cfg.model_dump())
    return {"ready_calls":len(ready),"view":ready[0] if ready else None,"issues":issues}

with TemporaryDirectory() as tmp:
    f=Path(tmp)/"fixture.env"
    f.write_text("LOCAL_JOB_JOB_LABEL=from-file\nLOCAL_JOB_MODE=dry\nLOCAL_JOB_WORKERS__SLOTS=4\n")
    staged={"LOCAL_JOB_JOB_LABEL":"from-env","LOCAL_JOB_WORKERS__SLOTS":"7"}
    receipt={
        "partial":run(KeepDefaults,staged,f),
        "replace":run(ReplaceDefaults,staged,f),
        "constructor":run(KeepDefaults,staged,f,job_label="from-init"),
        "missing":run(KeepDefaults,{}),
        "invalid":run(KeepDefaults,{**staged,"LOCAL_JOB_WORKERS__SLOTS":"99"},f)
    }
    assert receipt["partial"]["view"]=={"job_label":"from-env","mode":"dry","workers":{"timeout":50,"slots":7}}
    assert receipt["replace"]["view"]=={"job_label":"from-env","mode":"dry","workers":{"timeout":30,"slots":7}}
    assert receipt["constructor"]["view"]["job_label"]=="from-init"
    for case in ("partial","replace","constructor"):
        assert receipt[case]["ready_calls"]==1
    assert receipt["missing"]=={"ready_calls":0,"view":None,"issues":[{"where":["job_label"],"type":"missing"}]}
    assert receipt["invalid"]=={"ready_calls":0,"view":None,"issues":[{"where":["workers","slots"],"type":"less_than_equal"}]}
assert not Path(tmp).exists()
print(json.dumps({"pydantic_settings":version("pydantic-settings"),"pydantic":version("pydantic"),"cases":receipt,"cleanup":True},indent=2))
