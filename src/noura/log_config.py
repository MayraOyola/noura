import structlog

ALLOWED_LOG_FIELDS = {
    "doc_id",
    "duration_ms",
    "error_type",
    "event",
    "level",
    "timestamp",
}


# check if the log fields are allowed
def allowlist_processor(logger, method_name, event_dict):
    filtered_fields = {}
    for field, value in event_dict.items():
        if field in ALLOWED_LOG_FIELDS:
            filtered_fields[field] = value

    return filtered_fields


# configure structlog to use the allowlist processor
def configure_logging():
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            allowlist_processor,
            structlog.processors.JSONRenderer(),
        ],
    )
