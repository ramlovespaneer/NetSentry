from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional

class FlowInput(BaseModel):
    dur: Optional[float] = None
    proto: Optional[str] = None
    service: Optional[str] = None
    state: Optional[str] = None
    spkts: Optional[float] = None
    dpkts: Optional[float] = None
    sbytes: Optional[float] = None
    dbytes: Optional[float] = None
    rate: Optional[float] = None
    sttl: Optional[float] = None
    dttl: Optional[float] = None
    sload: Optional[float] = None
    dload: Optional[float] = None
    sloss: Optional[float] = None
    dloss: Optional[float] = None
    sinpkt: Optional[float] = None
    dinpkt: Optional[float] = None
    sres: Optional[float] = None
    dres: Optional[float] = None
    sdata: Optional[float] = None
    ddata: Optional[float] = None
    swin: Optional[float] = None
    dwin: Optional[float] = None
    stcpb: Optional[float] = None
    dtcpb: Optional[float] = None
    sflags: Optional[str] = None
    dflags: Optional[str] = None
    s_ecne: Optional[float] = None
    d_ecne: Optional[float] = None
    s_cne: Optional[float] = None
    d_cne: Optional[float] = None
    s_ce: Optional[float] = None
    d_ce: Optional[float] = None
    s_lcne: Optional[float] = None
    d_lcne: Optional[float] = None
    s_tcne: Optional[float] = None
    d_tcne: Optional[float] = None
    s_syn: Optional[float] = None
    d_syn: Optional[float] = None
    s_fin: Optional[float] = None
    d_fin: Optional[float] = None
    s_urg: Optional[float] = None
    d_urg: Optional[float] = None
    s_ctr: Optional[float] = None
    d_ctr: Optional[float] = None
    ct_srv_src: Optional[float] = None
    ct_srv_dst: Optional[float] = None
    ct_dst_ltm: Optional[float] = None
    ct_src_ltm: Optional[float] = None
    ct_dst_sport_ltm: Optional[float] = None
    ct_dst_src_ltm: Optional[float] = None
    # Optional flow metadata for persistence / idempotency
    flow_id: Optional[str] = None
    timestamp: Optional[str] = None
    source_ip: Optional[str] = None
    destination_ip: Optional[str] = None
    protocol: Optional[str] = None

    class Config:
        extra = "allow"
