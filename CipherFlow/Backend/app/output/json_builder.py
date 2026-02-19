def build_json_output(
    rings,
    account_to_ring,
    smurfing_hits,
    cycles,
    shell_paths,
    total_accounts,
    processing_time
):
    """
    Build a stable JSON structure for frontend visualization
    """

    output_rings = {}

    # Ensure rings are consistently structured
    for ring_id, ring in rings.items():
        # Ring may already be a dict or just a list
        if isinstance(ring, dict):
            members = (
                ring.get("members")
                or ring.get("accounts")
                or []
            )
            pattern_type = ring.get("pattern_type", "unknown")
        elif isinstance(ring, (list, tuple)):
            members = list(ring)
            pattern_type = "unknown"
        else:
            members = []
            pattern_type = "unknown"

        output_rings[str(ring_id)] = {
            "members": members,
            "pattern_type": pattern_type
        }

    return {
        "rings": output_rings,            # ✅ ALWAYS PRESENT
        "total_accounts": total_accounts,
        "processing_time": round(processing_time, 3),
        "cycles": cycles or [],
        "smurfing_hits": smurfing_hits or [],
        "shell_paths": shell_paths or []
    }