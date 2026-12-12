def add_sma(data, short_window, long_window):

    if short_window >= long_window:
        raise ValueError(
            "Short SMA must be smaller than Long SMA"
        )

    data['SMA_Short'] = (
        data['Close']
        .rolling(short_window)
        .mean()
    )
 
    data['SMA_Long'] = (
        data['Close']
        .rolling(long_window)
        .mean()
    )

    return data