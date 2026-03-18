#!/usr/bin/env python3
"""Run the full experiment with error handling."""

import sys
import logging

# Suppress debug logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

try:
    print("Starting full experiment pipeline...")
    sys.path.insert(0, 'c:\\Users\\shahi\\Desktop\\project\\ollama_bench')
    
    from scripts.run_experiments import main
    
    print("Calling main()...")
    main()
    print("Main completed successfully!")
    sys.exit(0)
    
except Exception as e:
    import traceback
    print(f"ERROR in main: {e}", file=sys.stderr)
    traceback.print_exc(file=sys.stderr)
    sys.exit(1)
