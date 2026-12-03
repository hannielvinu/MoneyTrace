# Sample trace `b62eec78498b7496f8b5e46ad5f1b543`

Captured with `OTEL_EXPORTER=jsonl` from a local run (spans file: see SPANS_FILE; the same spans go to Cloud Trace with `OTEL_EXPORTER=gcp`). Durations in ms; `http send/receive` sub-spans omitted.

```
POST /api/portal/reports  [10 ms]
  BackgroundTask run_investigation_pipeline  [175920 ms]
    moneytrace.pipeline  [175916 ms]
      coordinator  [105031 ms]
        invoke_workflow coordinator  [105019 ms]
          invoke_agent coordinator  [105012 ms]
            generate_content gemini-3.5-flash-lite  [840 ms] input_tokens=319 output_tokens=27 model=gemini-3.5-flash-lite
            execute_tool intake_agent  [7747 ms] name=intake_agent
              invoke_workflow intake_agent  [7746 ms]
                invoke_agent intake_agent  [7743 ms]
                  generate_content gemini-3.5-flash-lite  [4106 ms] input_tokens=737 output_tokens=10 model=gemini-3.5-flash-lite
                  execute_tool get_report  [5 ms] name=get_report
                  generate_content gemini-3.5-flash-lite  [1807 ms] input_tokens=820 output_tokens=69 model=gemini-3.5-flash-lite
                  execute_tool save_case_record  [12 ms] name=save_case_record
                  generate_content gemini-3.5-flash-lite  [1773 ms] input_tokens=975 output_tokens=18 model=gemini-3.5-flash-lite
            generate_content gemini-3.5-flash-lite  [6077 ms] input_tokens=378 output_tokens=29 model=gemini-3.5-flash-lite
            execute_tool investigation_agent  [41096 ms] name=investigation_agent
              invoke_workflow investigation_agent  [41095 ms]
                invoke_agent investigation_agent  [41091 ms]
                  generate_content gemini-3.5-flash-lite  [6042 ms] input_tokens=727 output_tokens=24 model=gemini-3.5-flash-lite
                  execute_tool lookup_transaction  [8 ms] name=lookup_transaction
                  generate_content gemini-3.5-flash-lite  [13339 ms] input_tokens=763 output_tokens=33 model=gemini-3.5-flash-lite
                  execute_tool lookup_transaction  [8 ms] name=lookup_transaction
                  generate_content gemini-3.5-flash-lite  [6930 ms] input_tokens=797 output_tokens=13 model=gemini-3.5-flash-lite
                  execute_tool search_related_incidents  [8 ms] name=search_related_incidents
                  generate_content gemini-3.5-flash-lite  [6509 ms] input_tokens=1186 output_tokens=10 model=gemini-3.5-flash-lite
                  execute_tool score_signals  [7 ms] name=score_signals
                  generate_content gemini-3.5-flash-lite  [6718 ms] input_tokens=1319 output_tokens=148 model=gemini-3.5-flash-lite
                  execute_tool submit_assessment  [0 ms] name=submit_assessment
                  generate_content gemini-3.5-flash-lite  [1483 ms] input_tokens=1493 output_tokens=37 model=gemini-3.5-flash-lite
            generate_content gemini-3.5-flash-lite  [2982 ms] input_tokens=458 output_tokens=33 model=gemini-3.5-flash-lite
            execute_tool guidance_agent  [40837 ms] name=guidance_agent
              invoke_workflow guidance_agent  [40836 ms]
                invoke_agent guidance_agent  [40832 ms]
                  generate_content gemini-flash-lite-latest  [6407 ms] input_tokens=2240 output_tokens=31 model=gemini-flash-lite-latest
                  execute_tool search_advisories  [278 ms] name=search_advisories
                  generate_content gemini-flash-lite-latest  [33818 ms] input_tokens=4081 output_tokens=1593 model=gemini-flash-lite-latest
            generate_content gemini-3.5-flash-lite  [5387 ms] input_tokens=2098 output_tokens=1 model=gemini-3.5-flash-lite
      guard  [0 ms]
      grounding_check  [70854 ms]
        invoke_workflow guidance_agent  [38307 ms]
          invoke_agent guidance_agent  [38303 ms]
            generate_content gemini-flash-lite-latest  [36338 ms] input_tokens=2320 output_tokens=29 model=gemini-flash-lite-latest
            execute_tool search_advisories  [307 ms] name=search_advisories
            generate_content gemini-flash-lite-latest  [1571 ms] input_tokens=4134 output_tokens=312 model=gemini-flash-lite-latest
```
