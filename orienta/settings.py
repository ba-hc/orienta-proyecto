LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "sanitize_pii": {
            "()": "orienta.security.PIISanitizingFilter",
        },
    },
    "formatters": {
        "safe": {
            "format": "[{levelname}] {asctime} {name}: {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "filters": ["sanitize_pii"],
            "formatter": "safe",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
}
