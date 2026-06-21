1|#!/usr/bin/env python3
2|"""
3|CLI Meteo Target Dashboard
4|
5|A command-line interface for monitoring meteorological TARP (Triggered Action Response Plan)
6|status at the mine site. This application displays real-time weather conditions and
7|TARP status indicators in the console.
8|
9|Usage:
10|    python cli_dashboard.py [--once] [--interval SECONDS] [--no-color] [--show-thresholds]
11|
12|Options:
13|    --once              Display status once and exit (default: continuous monitoring)
14|    --interval SECONDS  Refresh interval in seconds (default: 300)
15|    --no-color          Disable colored output
16|    --show-thresholds   Show TARP thresholds reference
17|    --help              Show this help message
18|"""
19|
20|import argparse
21|import logging
22|import sys
23|import time
24|from datetime import datetime
25|
26|# Ensure stdout and stderr use utf-8 encoding for emojis on Windows
27|if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
28|    try:
29|        sys.stdout.reconfigure(encoding='utf-8')
30|    except Exception:
31|        pass
32|if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
33|    try:
34|        sys.stderr.reconfigure(encoding='utf-8')
35|    except Exception:
36|        pass
37|
38|from config import APP_TITLE, REFRESH_INTERVAL
39|from data.data_manager import DataManager
40|from logic.tarp_analyzer import analyze_tarp_conditions
41|from cli_display import CLIDisplay
42|
43|
44|class CLIDashboard:
45|    """Main CLI dashboard application."""
46|
47|    def __init__(self, use_color: bool = True, refresh_interval: int = REFRESH_INTERVAL, verbose: bool = False):
48|        """Initialize the CLI dashboard."""
49|        self.data_manager = DataManager()
50|        self.display = CLIDisplay(use_color)
51|        self.refresh_interval = refresh_interval
52|        self.consecutive_failures = 0
53|        self.max_consecutive_failures = 5
54|
55|        # Configure logging
56|        logging.basicConfig(
57|            level=logging.INFO if verbose else logging.WARNING,
58|            format='%(asctime)s - %(levelname)s - %(message)s'
59|        )
60|        self.logger = logging.getLogger(__name__)
61|
62|    def run_once(self, show_thresholds: bool = False):
63|        """Run the dashboard once and exit."""
64|        try:
65|            self.display.clear_screen()
66|            self.display.print_header()
67|
68|            if show_thresholds:
69|                self.display.print_thresholds()
70|
71|            # Fetch and display data
72|            success = self.refresh_display()
73|            if not success:
74|                self.display.print_error("Failed to fetch weather data")
75|                return False
76|
77|            return True
78|
79|        except KeyboardInterrupt:
80|            self.display.print_info("Interrupted by user")
81|            return False
82|        except Exception as e:
83|            self.logger.error(f"Error in run_once: {e}")
84|            self.display.print_error(f"Application error: {e}")
85|            return False
86|
87|    def run_continuous(self, show_thresholds: bool = False):
88|        """Run the dashboard in continuous monitoring mode."""
89|        try:
90|            self.logger.info("Starting continuous monitoring mode")
91|
92|            while True:
93|                self.display.clear_screen()
94|                self.display.print_header()
95|
96|                if show_thresholds:
97|                    self.display.print_thresholds()
98|
99|                # Fetch and display data
100|                success = self.refresh_display()
101|
102|                if success:
103|                    self.consecutive_failures = 0
104|                    self.display.print_info(f"Next update in {self.refresh_interval} seconds...")
105|                    self.display.print_info("Press Ctrl+C to exit")
106|                else:
107|                    self.consecutive_failures += 1
108|                    if self.consecutive_failures >= self.max_consecutive_failures:
109|                        self.display.print_error(f"Too many consecutive failures ({self.consecutive_failures}). Exiting.")
110|                        return False
111|
112|                    self.display.print_error(f"Failed to fetch data ({self.consecutive_failures}/{self.max_consecutive_failures})")
113|                    self.display.print_info(f"Retrying in {self.refresh_interval} seconds...")
114|
115|                # Wait for next refresh
116|                time.sleep(self.refresh_interval)
117|
118|        except KeyboardInterrupt:
119|            self.display.print_info("Monitoring stopped by user")
120|            return True
121|        except Exception as e:
122|            self.logger.error(f"Error in continuous mode: {e}")
123|            self.display.print_error(f"Application error: {e}")
124|            return False
125|
126|    def refresh_display(self) -> bool:
127|        """Refresh and display the current TARP status."""
128|        try:
129|            # Fetch current weather data
130|            weather_data = self.data_manager.fetch_current_weather()
131|            if weather_data is None:
132|                return False
133|
134|            # Fetch historical data for trends
135|            historical_data = self.data_manager.fetch_historical_weather()
136|
137|            # Analyze TARP conditions
138|            tarp_analysis = analyze_tarp_conditions(weather_data, historical_data)
139|
140|            # Display timestamp
141|            timestamp = tarp_analysis.get("timestamp")
142|            if timestamp:
143|                try:
144|                    dt = datetime.fromisoformat(str(timestamp))
145|                    self.display.print_timestamp(dt)
146|                except (ValueError, TypeError):
147|                    self.display.print_timestamp()
148|
149|            # Display overall status
150|            self.display.print_overall_status(tarp_analysis)
151|
152|            # Display status cards side by side
153|            wind_status = tarp_analysis["wind"]
154|            cold_status = tarp_analysis["cold"]
155|            heat_status = tarp_analysis.get("heat")
156|
157|            # Print status cards side-by-side
158|            self.display.print_status_cards_row(
159|                [
160|                    ("Wind TARP Status", wind_status),
161|                    ("Cold Weather TARP Status", cold_status),
162|                    *([("Heat Stress TARP Status", heat_status)] if heat_status else [])
163|                ]
164|            )
165|
166|            # Print weather data and details side by side
167|            self.display.print_details_columns(weather_data, historical_data, cold_status, heat_status)
168|
169|            return True
170|
171|        except Exception as e:
172|            self.logger.error(f"Error refreshing display: {e}")
173|            return False
174|
175|
176|def main():
177|    """Main entry point."""
178|    parser = argparse.ArgumentParser(
179|        description="CLI Meteo Target Dashboard - Monitor weather TARP status",
180|        formatter_class=argparse.RawDescriptionHelpFormatter,
181|        epilog=__doc__
182|    )
183|
184|    parser.add_argument(
185|        "--once",
186|        action="store_true",
187|        help="Display status once and exit (default: continuous monitoring)"
188|    )
189|
190|    parser.add_argument(
191|        "--interval",
192|        type=int,
193|        default=REFRESH_INTERVAL,
194|        help=f"Refresh interval in seconds (default: {REFRESH_INTERVAL})"
195|    )
196|
197|    parser.add_argument(
198|        "--no-color",
199|        action="store_true",
200|        help="Disable colored output"
201|    )
202|
203|    parser.add_argument(
204|        "--show-thresholds",
205|        action="store_true",
206|        help="Show TARP thresholds reference"
207|    )
208|
209|    parser.add_argument(
210|        "--verbose",
211|        action="store_true",
212|        help="Enable verbose logging output"
213|    )
214|
215|    args = parser.parse_args()
216|
217|    # Create dashboard instance
218|    dashboard = CLIDashboard(
219|        use_color=not args.no_color,
220|        refresh_interval=args.interval,
221|        verbose=args.verbose
222|    )
223|
224|    # Run the dashboard
225|    if args.once:
226|        success = dashboard.run_once(show_thresholds=args.show_thresholds)
227|        sys.exit(0 if success else 1)
228|    else:
229|        success = dashboard.run_continuous(show_thresholds=args.show_thresholds)
230|        sys.exit(0 if success else 1)
231|
232|
233|if __name__ == "__main__":
234|    main()