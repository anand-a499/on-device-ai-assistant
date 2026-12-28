# &#x20;Results

# 

# | Measure | Before (embedding) | After (hybrid) |

# |---|---|---|

# | Accuracy | 76% | 76% |

# | Average time (s) | 4.44 | 4.02 |

# | Model memory (GB) | 2.12 | 2.12 |

# | Made-up rate | 12% | 20% |

# 

# Change tested: embedding search only vs hybrid search (embedding + BM25).

# Hybrid did not improve accuracy and made up more answers. It did find the Machine Learning credits, which embedding search missed. The time difference is from a single run, so it is not conclusive.

# 

# &#x20;Three worst failures (hybrid)

# 

# 1\. Question: Which courses are listed in Semester III?

# What went wrong: It listed open electives from Semesters V and VII.

# Fix: Keep each semester heading together with its courses when chunking.

# 

# 2\. Question: In which semester does the first AI course appear?

# What went wrong: It said Semester III instead of Semester IV.

# Fix: Tag every chunk with its semester.

# 

# 3\. Question: What is the combined credit total of Humanities, Basic Science and Engineering Science courses?

# What went wrong: It answered 48, although its own sum showed 60.

# Fix: Do the arithmetic in code instead of in the model.

