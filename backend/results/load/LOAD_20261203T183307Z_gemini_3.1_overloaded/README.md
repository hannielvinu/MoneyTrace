# Invalid Gemini load run (kept for transparency)
All 24 cases fell back to rules: the coordinator tier ran on gemini-3.1-flash-lite, which answered every call with
503 "high demand" (65 times, outlasting 6 retries with up to 64 s back-off). Not a measurement of the agents.
Re-run with the fast tier moved to gemini-3.5-flash-lite.
