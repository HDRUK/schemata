from enum import Enum

class MissingValueReason(Enum):
    NOT_APPLICABLE = 'not applicable'
    NOT_COLLECTED = 'not collected'
    NOT_PROVIDED = 'not provided'
    RESTRICTED_ACCESS = 'restricted access'
