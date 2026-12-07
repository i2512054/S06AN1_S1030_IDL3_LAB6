from spyne import ComplexModel, Unicode, Float, Boolean

class Operation02Output(ComplexModel):
    __namespace__ = "IC.S06AN1-S1030.IDL03"
    purchase = Float(nullable=False)
    sale = Float(nullable=False)

class Operation06Input(ComplexModel):
    __namespace__ = "IC.S06AN1-S1030.IDL03"
    source_account = Unicode(nullable=False)
    deposit_amount = Float(nullable=False)
    is_preferred_account = Boolean(nullable=False)

class Operation06Output(ComplexModel):
    __namespace__ = "IC.S06AN1-S1030.IDL03"
    transaction_id = Unicode
    new_simulated_balance = Float
    status_operation = Unicode
    message_description = Unicode