class WeatherFetchError(Exception):
    """Raised when the Weather adapter cannot retrieve data."""


class QuoteFetchError(Exception):
    """Raised when the Quote adapter cannot retrieve data."""


class NewsFetchError(Exception):
    """Raised when the News adapter cannot retrieve data."""


class GithubFetchError(Exception):
    """Raised when the GitHub adapter cannot retrieve data."""
