def square_sum(freq):
    simpson=sum(k*k*copies for k,copies in freq.items())
    return simpson
