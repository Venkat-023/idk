# app/api/upload.py

import time
import tempfile
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.ingestion.csv_parser import parse_csv
from app.storage.account_profile import build_account_profiles
from app.storage.temporal_index import TemporalIndex
from app.graph.adjacency import Graph
from app.detection.smurfing import detect_smurfing
from app.detection.cycle_detector import detect_cycles
from app.detection.shell_detector import detect_shell_networks
from app.scoring.ring_builder import build_fraud_rings
from app.output.json_builder import build_json_output

router = APIRouter()

@router.post("/analyze/upload")
async def analyze_uploaded_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files allowed")

    start = time.time()

    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    txns = parse_csv(tmp_path)
    account_db = build_account_profiles(txns)

    temporal_index = TemporalIndex()
    temporal_index.build(txns)

    graph = Graph()
    graph.build(txns)

    smurfing_hits = detect_smurfing(account_db, temporal_index)
    cycles = detect_cycles(graph, temporal_index, account_db)
    shell_paths = detect_shell_networks(graph, account_db)

    rings, account_to_ring = build_fraud_rings(
        graph,
        cycles,
        shell_paths,
        smurfing_hits
    )

    return build_json_output(
        rings=rings,
        account_to_ring=account_to_ring,
        smurfing_hits=smurfing_hits,
        cycles=cycles,
        shell_paths=shell_paths,
        total_accounts=len(account_db.store),
        processing_time=time.time() - start
    )