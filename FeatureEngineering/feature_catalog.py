from feature_functions import (flag_geographical_inconsistency_by_credit_card,flag_high_transaction_value_by_credit_card)

FEATURE_REGISTRY = {
    "HighTransactionFlag": flag_high_transaction_value_by_credit_card,
    "GeographicalInconsistencyFlag": flag_geographical_inconsistency_by_credit_card
}

FEATURE_WEIGHTS = {
    "HighTransactionFlag": 0.4,
    "GeographicalInconsistencyFlag": 0.3
}
