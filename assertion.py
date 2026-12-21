from equivalence import aggregate_results


# E07 - Check sequential/concurrent equivalence
def assert_results(seq_results,seq_errors,con_results,con_errors,total_input):

    seq_counts = aggregate_results(seq_results,seq_errors)
    con_counts = aggregate_results(con_results,con_errors)

    total_seq = sum(seq_counts.values())
    total_con = sum(con_counts.values())


    assert seq_counts == con_counts,'The sequential counts and concurrent counts donot match'
    assert seq_errors == con_errors,'The sequential error count and concurrent error count donot match'
    assert seq_results == con_results,'The sequential results count and concurrent results count donot match'
    assert total_input == total_seq,'The total count and sequential counts donot match'
    assert total_input == total_con,'The total counts and concurrent counts donot match'

    print('Equivalence checks PASSED')

    return total_seq,total_con,seq_counts,con_counts
