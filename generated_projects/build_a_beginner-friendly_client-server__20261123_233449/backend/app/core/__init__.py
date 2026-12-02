"""Core utilities package for the calculator backend.

This package currently contains shared utilities such as configuration
settings and helper functions that can be used across the application.
"""

# Public interface of the core package
__all__ = ["__version__", "get_env_var"]

# A simple version constant that can be used by other modules
__version__: str = "0.1.0"


+def get_env_var(name: str, default: str | None = None) -> str | None:
+    """Return the value of an environment variable or a default.
+
+    Parameters
+    ----------
+    name: str
+        The name of the environment variable to retrieve.
+    default: str | None, optional
+        The value to return if the environment variable is not set.
+
+    Returns
+    -------
+    str | None
+        The value of the environment variable or the provided default.
+    """
+    import os
+
+    return os.getenv(name, default)