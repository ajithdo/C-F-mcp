"""supra.exceptions — standard alias for supra.errors.

Both module names resolve to the same set of public names.  Library
consumers may use whichever feels more idiomatic; ``supra.errors``
remains the canonical location.
"""

from __future__ import annotations

from supra.errors import EXIT_CODE_MAP as EXIT_CODE_MAP
from supra.errors import AuthExpiredError as AuthExpiredError
from supra.errors import AuthLoginTimeoutError as AuthLoginTimeoutError
from supra.errors import AuthMissingError as AuthMissingError
from supra.errors import BrowserSessionClosedError as BrowserSessionClosedError
from supra.errors import ConfigurationError as ConfigurationError
from supra.errors import ContentPolicyError as ContentPolicyError
from supra.errors import DataIntegrityError as DataIntegrityError
from supra.errors import DataMigrationError as DataMigrationError
from supra.errors import DataStoreError as DataStoreError
from supra.errors import FlowApiError as FlowApiError
from supra.errors import NetworkError as NetworkError
from supra.errors import ProblemDetails as ProblemDetails
from supra.errors import RateLimitError as RateLimitError
from supra.errors import SecurityError as SecurityError
from supra.errors import SupraError as SupraError
from supra.errors import TransportTimeoutError as TransportTimeoutError
from supra.errors import UiSelectorDriftError as UiSelectorDriftError
from supra.errors import UpscaleUnavailableError as UpscaleUnavailableError
from supra.errors import WafRejectionError as WafRejectionError
from supra.errors import WireFormatError as WireFormatError
