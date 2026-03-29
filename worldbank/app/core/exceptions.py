class WorldBankException(Exception):
    """Exceção base para erros relacionados ao World Bank"""
    pass

class WorldBankAPIClientError(WorldBankException):
    """Erro na requisição à API do World Bank"""
    pass

class WorldBankNoDataError(WorldBankException):
    """Dados não encontrados para os parâmetros fornecidos"""
    pass

class ValidationError(WorldBankException):
    """Erro de validação de parâmetros"""
    pass

class ForecastError(WorldBankException):
    """Erro no cálculo de previsão VAR"""
    pass