import numpy as np

num_trials = 10000
message_length = 120
value_upper_bound = 83
run_length = 24

data = np.random.randint(0, value_upper_bound, (num_trials, message_length))

found = 0
for trial_idx in range(num_trials):
    for start in range(message_length - run_length):
        end = start + run_length
        if len(np.unique(data[trial_idx, start:end])) == run_length:
            found += 1
            break

print(f"In {found} out of {num_trials} sequences of {message_length} numbers in range {(0, value_upper_bound)} there was a run of {run_length} distinct letters")
