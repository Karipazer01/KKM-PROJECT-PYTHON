from equivalence import aggregate_results


# E07 - Check sequential/concurrent equivalence
def assert_results(seq_results,seq_errors,con_results,con_errors,total_input):
    """
    Verify the equivalence of sequential and concurrent execution
    by comparing readings, errors, counts and total processed records.

    Returns the processed totals and aggregated counts for both modes.
    """
    seq_counts = aggregate_results(seq_results,seq_errors)
    con_counts = aggregate_results(con_results,con_errors)

    total_seq = sum(seq_counts.values())
    total_con = sum(con_counts.values())


    assert seq_counts == con_counts,'The sequential counts and concurrent counts do not match'
    assert seq_errors == con_errors,'The sequential error count and concurrent error count do not match'
    assert seq_results == con_results,'The sequential results count and concurrent results count do not match'
    assert total_input == total_seq,'The total count and sequential counts do not match'
    assert total_input == total_con,'The total counts and concurrent counts do not match'

    print('Equivalence checks PASSED')

    return total_seq,total_con,seq_counts,con_counts
