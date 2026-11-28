class AccountState:

    def __init__(self):
        self.wallets = {}
        self.total_balance = None
        self.preferred_currency = None

    def update_wallet_balance(self, currency, balance):
        self.wallets[currency] = balance

    def get_wallet_balance(self, currency):
        return self.wallets.get(currency)