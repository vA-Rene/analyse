# Kit ideas: 300 proposals for further elements

A brainstorm, not a plan. None of these are built. The 32 elements that exist today are listed
in `README.md` and are not repeated here.

Each line: `name`, what it draws, and a question it would answer.

Data tags (my estimate, not checked per endpoint):
**G** Garmin data the device can already fetch · **F** needs the FIT file or activity details ·
**W** weather (Open-Meteo) · **M** memory or something the user said · **–** no data needed

## 1. Time series and trends (28)

1. `sparkline` **G** A tiny line without axes, to sit inside a sentence or table cell. "How is my resting heart rate doing?"
2. `dual_axis_line` **G** Two measures with different units over the same days. "Does my sleep follow my training?"
3. `range_line` **G** Line with a min-max ribbon per day. "How much did my heart rate vary each day?"
4. `rolling_average` **G** Raw values as dots, 7-day average as a line. "Is my sleep really getting worse?"
5. `step_line` **G** Line that changes in steps, for values that hold for a while. "When did my VO2max change?"
6. `slope_chart` **G** Two points in time joined by straight lines, one per measure. "What changed between spring and now?"
7. `bump_chart` **G** Ranks over time. "Which sport took most of my time each month?"
8. `stream` **G** Stacked area that flows around a centre line. "How did my sport mix shift over the year?"
9. `stacked_area` **G** Shares over time filling the full height. "How has my intensity mix developed?"
10. `candle_days` **G** One candle per day: lowest, resting, average and highest heart rate. "What did my heart do this week?"
11. `horizon` **G** A long series folded into a narrow strip with darker bands. "Show me my stress for the whole year."
12. `cumulative_race` **G** This year's running total against last year's. "Am I ahead of last year?"
13. `year_overlay` **G** Several years drawn over the same January-to-December axis. "Is this my best spring?"
14. `before_after_line` **G** A line with a vertical cut and the mean on each side. "Did the new bedtime help?"
15. `anomaly_line` **G** Line where only the outliers get a marker. "Were there any odd days?"
16. `trend_arrow_row` **G** A row of arrows, one per measure, angle shows the slope. "What is going up and what down?"
17. `week_shape` **G** Average Monday to Sunday pattern as seven bars. "What does my typical week look like?"
18. `day_shape` **G** Average 24-hour curve over many days. "When in the day is my energy lowest?"
19. `lag_pair` **G** Two lines, one shifted by a day. "Do I sleep worse the night after intervals?"
20. `plateau_marker` **G** Line with shaded flat stretches. "Since when have I stopped improving?"
21. `best_stretch` **G** Line with the best consecutive period framed. "When was I in my best shape?"
22. `min_max_labels` **G** Line that labels only its highest and lowest point. "What were the extremes?"
23. `projection_cone` **G** Line that widens into a cone for the coming weeks. "Where will I be in six weeks?"
24. `target_line` **G·M** Line approaching a horizontal target with the gap labelled. "How far am I from my goal?"
25. `seasonal_ribbon` **G** This month's values on a ribbon of the same month in earlier years. "Is this normal for November?"
26. `dot_strip_time` **G** One dot per day on a line, size by value. "How regular was I?"
27. `difference_bars` **G** Bars up and down from zero: change against the week before. "Which weeks went up, which down?"
28. `threshold_crossings` **G** Line with every crossing of a threshold counted. "How often did I go above zone 4?"

## 2. Comparisons (22)

29. `dumbbell` **G** Two dots joined by a line per row: then and now. "What improved since January?"
30. `paired_bars` **G** Two bars side by side per category. "This week against last week?"
31. `butterfly` **G** Bars growing left and right from a centre axis. "Weekdays against weekends?"
32. `bullet` **G·M** Bar with a target tick and grey quality ranges behind it. "Am I within my target?"
33. `lollipop` **G** Thin stem with a dot, lighter than bars for many rows. "My ten fastest runs?"
34. `ranked_dots` **G** Values as dots on one line, the newest highlighted. "Where does today's run rank?"
35. `percent_change_tiles` **G** Tiles with a number and a plus or minus percentage. "What changed this month?"
36. `versus_card` **G** Two columns with a winner mark per row. "Was the race better than last year's?"
37. `me_vs_usual` **G** One marker on a band of my own usual range, per measure. "Is today a normal day?"
38. `small_multiples` **G** The same small chart repeated per sport or per week. "Show me each week of the last eight."
39. `index_100` **G** Several measures rescaled to start at 100. "What grew fastest?"
40. `gap_chart` **G·M** Planned and done as two lines, the area between them shaded. "Where did I fall behind the plan?"
41. `pace_ladder` **G** Distances from 1 km to half marathon with my best pace as rungs. "How do my best times compare?"
42. `split_comparison` **F** Kilometre splits of two runs as mirrored bars. "Where was I faster than last time?"
43. `sport_triptych` **G** Three equal panels for swim, bike, run with the same measures. "How balanced is my training?"
44. `left_right` **F** Two half circles for left and right balance. "Do I load both legs evenly?"
45. `scorecard` **G** Rows with value, usual value and a three-step mark. "Give me the numbers at a glance."
46. `ratio_bar` **G** One bar split in two, with the ratio written large. "How much easy against hard?"
47. `ghost_bars` **G** Solid bars with hollow outline bars of the previous period behind them. "Is this month bigger than last?"
48. `delta_table` **G** Table with a small bar in each cell showing the change. "What changed across all measures?"
49. `pair_slope_grid` **G** Many tiny slope lines in a grid, one per week. "Do I fade in every long run?"
50. `equivalent` **G** A value translated into something familiar. "What do 506 swim kilometres mean?"

## 3. Distributions and shares (18)

51. `histogram` **G** Counts per value range. "How long do I usually sleep?"
52. `box_row` **G** Box with median and spread per category. "On which weekday do I sleep best?"
53. `dot_histogram` **G** Every run as one stacked dot. "How are my run distances spread?"
54. `waffle` **G** A 10 by 10 grid of squares filled by share. "How much of my time was easy?"
55. `pie` **G** Circle in up to four slices. "How is my training split by sport?"
56. `donut_split` **G** Ring in slices with a total in the middle. "Where did the 43 hours go?"
57. `treemap` **G** Nested rectangles sized by time. "What made up my year?"
58. `pictogram_row` **G** One small symbol per unit. "How many runs this month?"
59. `stacked_100_days` **G** One full-height bar per day, split into sleep, sitting, moving. "How do my days divide up?"
60. `zone_pyramid` **G** Heart rate zones as a pyramid, widest where most time was spent. "Is my training pyramid-shaped?"
61. `percentile_marker` **G** My own distribution as a curve with today marked. "How unusual was last night?"
62. `cumulative_share` **G** Sorted bars with a rising total line. "Do a few long runs make up most of my kilometres?"
63. `bee_swarm` **G** Dots spread sideways so none overlap. "Show every run by pace."
64. `two_humps` **G** Two overlaid outlines for two periods. "Has my easy pace shifted?"
65. `bucket_table` **G** Ranges as rows with a count and a bar. "How many runs under 5, 5 to 10, over 10 km?"
66. `share_strip` **G** A single thin strip in patterns, to sit under a headline. "What was this week made of?"
67. `quadrant` **G** Scatter cut into four labelled fields. "Hard and long, or easy and short?"
68. `heat_table` **G** Table whose cells are shaded by value. "Which weekday and hour do I train most?"

## 4. Calendars and rhythm (22)

69. `week_strip` **G** Seven boxes with one symbol each. "What did I do this week?"
70. `two_week_strip` **G·M** Last week and next week in one row. "What is behind me and what is ahead?"
71. `year_ring` **G** The year as a circle of 52 segments. "When was I most active?"
72. `weekday_wheel` **G** Seven spokes, length by average value. "Which is my strongest day?"
73. `hour_grid` **G** Seven days by 24 hours, filled where I was active. "At what times do I train?"
74. `streak_chain` **G** Linked circles, broken where a day was missed. "How long is my streak?"
75. `rest_day_marks` **G** Calendar that marks only the rest days. "Do I rest often enough?"
76. `sport_calendar` **G** Month with a different symbol per sport. "How did I mix the sports?"
77. `load_calendar` **G** Month where the square size shows the day's load. "Where were the heavy days?"
78. `countdown_calendar` **M** Remaining days as boxes to cross off. "How many days until the race?"
79. `season_bar` **G·M** The year as one bar with phases and a marker for today. "Where in the season am I?"
80. `bedtime_calendar` **G** Month with a small clock hand per day. "How regular are my bedtimes?"
81. `weekend_compare` **G** Calendar with weekends framed and summed. "Do I overdo the weekends?"
82. `month_columns` **G** Twelve narrow columns of day dots. "Show me the whole year at once."
83. `longest_gap` **G** Timeline that highlights the longest break. "What was my longest pause?"
84. `first_last` **G** The first and the latest activity of the year as two cards. "How did the year begin, where am I now?"
85. `anniversary` **G** Today a year ago beside today. "What did I do a year ago?"
86. `rhythm_bars` **G** Days as bars in a repeating pattern, breaks in the pattern marked. "Do I keep my rhythm?"
87. `time_of_day_dots` **G** Each activity as a dot on a morning-to-evening axis. "Am I a morning or evening runner?"
88. `week_number_ladder` **G** Weeks as rungs, filled if the goal was met. "In how many weeks did I reach my goal?"
89. `holiday_gap` **G** Calendar with missing-data days hatched. "For which days is there no data?"
90. `moon_week` **G** Seven circles filled like moon phases by completion. "How complete was each day?"

## 5. Single values and gauges (22)

91. `big_number_trend` **G** Large number with a small arrow and the change. "What is my resting heart rate?"
92. `number_with_spark` **G** Large number with a sparkline underneath. "How is my weight?"
93. `thermometer` **G·W** Vertical tube filled to a value. "How warm will it be?"
94. `level_bar` **G** Horizontal bar with three named ranges. "Is my stress low, medium or high?"
95. `traffic_light` **G** Three circles, one filled. "Train hard, easy, or rest?"
96. `dial_pair` **G** Two small gauges side by side. "Body and mind, how are both?"
97. `stopwatch` **G** A watch face showing a duration. "How long was I out?"
98. `odometer` **G** Digits in boxes like a mileage counter. "How many kilometres this year?"
99. `fraction` **G·M** Two numbers as a large fraction. "How many sessions done of how many?"
100. `progress_steps` **G·M** A row of circles, filled up to the current step. "Which week of the plan am I in?"
101. `fuel_gauge` **G** Quarter circle from empty to full. "How much is left in the tank?"
102. `stars` **G** One to five filled stars. "How good was my night?"
103. `grade_letter` **G** One large letter with a short reason. "Give my week a grade."
104. `plus_minus` **G** A large plus or minus value against a baseline. "Above or below normal?"
105. `range_number` **G** A value written as from-to. "What pace should I run today?"
106. `tally` **G** Tally marks in groups of five. "How many swims this month?"
107. `hourglass` **M** Sand split between top and bottom. "How much of the preparation is left?"
108. `water_glass` **M** A glass filled to a level. "How much have I drunk?"
109. `twin_number` **G** Two large numbers with a small word between them. "Sleep and energy this morning?"
110. `number_in_words` **G** A value written out as a short phrase. "Just tell me in a word."
111. `rank_badge` **G** A place number with "of N". "Where does this run rank?"
112. `mini_meter_row` **G** Five tiny level bars in one line. "A one-line status of everything?"

## 6. Sleep (18)

113. `sleep_clock` **G** Night as an arc on a 12-hour face from bedtime to wake time. "When did I sleep?"
114. `sleep_stack` **G** One stacked bar per night: deep, light, REM, awake. "How was my sleep composed this week?"
115. `sleep_debt_tank` **G** A tank that drains with every short night. "How much sleep do I owe?"
116. `bedtime_scatter` **G** Bedtime against sleep length. "Do I sleep longer when I go to bed earlier?"
117. `wake_ups` **G** Night as a line with a tick for each waking. "How often did I wake?"
118. `sleep_regularity` **G** Bedtimes as dots on a time axis with the spread marked. "How regular am I?"
119. `sleep_need` **G** Slept hours against needed hours, as two bars. "Did I get enough?"
120. `nap_marks` **G** Day strip with naps as small blocks. "Did the nap help?"
121. `night_heart` **G** Heart rate through the night as a curve with the low point marked. "When did my body calm down?"
122. `sleep_before_after` **G** Sleep on nights after training days against rest days. "Do I sleep worse after hard days?"
123. `weekday_sleep` **G** Seven bars: average sleep per weekday. "Which night is my shortest?"
124. `social_jetlag` **G** Two bars offset in time: weekday and weekend sleep window. "How far do my weekends shift?"
125. `sleep_score_row` **G** Seven circles, filled by the night's quality. "How were my last seven nights?"
126. `wind_down` **G** The hour before bed as a stress curve. "Do I calm down before bed?"
127. `sleep_target_window` **G·M** Tonight's recommended bed and wake time as a window. "When should I go to bed?"
128. `first_cycle` **G** Only the first 90 minutes of the night, enlarged. "Did I fall asleep quickly?"
129. `breathing_night` **G** Breathing rate through the night with the usual band. "Was my breathing normal?"
130. `sleep_month_ribbon` **G** Thirty nights as thin vertical bars on a clock axis. "Show me a month of nights."

## 7. Activities and sessions (28)

131. `elevation_profile` **F** Height over distance as a filled outline. "How hilly was it?"
132. `pace_profile` **F** Pace over distance, faster drawn higher. "Where did I slow down?"
133. `pace_and_elevation` **F** Pace line over the elevation outline. "Did the hills cost me pace?"
134. `heart_rate_zones_strip` **F** The run as one strip, shaded by zone. "When was I in which zone?"
135. `split_table` **F** Kilometre, pace, heart rate, with the fastest row marked. "Give me my splits."
136. `negative_split` **F** First half and second half as two bars. "Did I run the second half faster?"
137. `interval_bars` **F** One bar per repetition with recovery gaps between. "Were my intervals even?"
138. `cadence_line` **F** Steps per minute over the run. "Did my cadence drop when I got tired?"
139. `drift` **F** Heart rate rising at constant pace, with the rise labelled. "Did my heart rate drift?"
140. `effort_blocks` **G** Sessions of the week as blocks, area by duration times intensity. "Which session was the heaviest?"
141. `session_card` **G** One activity as a compact card: sport, distance, time, pace, heart rate. "What was my last session?"
142. `session_stack` **G** The last five activities as stacked cards. "What did I do lately?"
143. `lap_table` **F** Pool lengths or laps with times and stroke count. "How even were my lengths?"
144. `swim_pace_bars` **F** Pace per 100 metres with rests shown as gaps. "How did my swim go?"
145. `power_curve` **F** Best power over durations from seconds to hours. "What can I hold for 20 minutes?"
146. `gear_of_the_day` **M** Which bike or shoes were used, with their total distance. "What did I ride today?"
147. `warmup_main_cooldown` **F** The session cut into three labelled parts. "How long was my warm-up?"
148. `time_in_zone_bars` **G** Five horizontal bars with minutes per zone. "How hard was that?"
149. `stop_marks` **F** Route timeline with standing time as gaps. "How long did I stand still?"
150. `brick` **G** Two activities joined, with the changeover time between. "How was my transition?"
151. `race_segments` **G** Swim, T1, bike, T2, run as one divided bar. "Where did my race time go?"
152. `effort_vs_plan` **F·M** Planned and actual session structure as two rows of blocks. "Did I do what was planned?"
153. `fastest_kilometre` **F** One highlighted split with the others faded. "What was my fastest kilometre?"
154. `finishing_kick` **F** Only the last kilometre, enlarged. "Did I have a finish left?"
155. `fatigue_curve` **F** Pace per repetition with a fitted line. "At which repetition did I break?"
156. `heart_rate_recovery` **F** Heart rate in the two minutes after stopping. "How quickly did I recover?"
157. `session_compare_same_route` **F** Today's run against the best on the same route. "Was I faster than usual here?"
158. `weekly_long_run` **G** One bar per week showing only the longest run. "Are my long runs growing?"

## 8. Routes and places (12)

159. `route_with_elevation` **F** Route line above its elevation outline. "Where on the route were the climbs?"
160. `route_pace_shaded` **F** Route line, thicker where I was faster. "Where was I fast?"
161. `out_and_back` **F** The way out and the way back as two parallel lines. "Was the way back slower?"
162. `start_points` **F** Dots for where activities started. "Where do I usually start?"
163. `distance_circle` **G** A circle around home with the radius I covered. "How far did I get?"
164. `loop_counter` **F** One loop drawn once with the number of rounds. "How many laps did I run?"
165. `pool_lanes` **F** Lengths as back-and-forth lines in a lane. "How many lengths was that?"
166. `track_oval` **F** A 400-metre oval with my laps as ticks. "How far on the track?"
167. `climb_list` **F** The climbs of a ride as small triangles with height. "Which climbs were in there?"
168. `as_the_crow_flies` **G** The total distance as a straight line between two cities. "How far have I run this year?"
169. `route_thumbnail_row` **F** The last five routes as small outlines. "Which routes did I run?"
170. `turnaround_marker` **F** Route with the furthest point from home marked. "Where did I turn around?"

## 9. Body and health (18)

171. `resting_hr_band` **G** Today's value on my own normal band. "Is my resting heart rate normal?"
172. `sick_check` **G** Three measures with a mark each: heart rate, breathing, sleep. "Am I getting ill?"
173. `stress_day` **G** Stress over the day as filled columns. "When was I stressed today?"
174. `stress_vs_rest` **G** Minutes stressed against minutes resting as two bars. "Did I get any rest today?"
175. `energy_ledger` **G** Charged overnight and spent during the day as two columns. "Where did my energy go?"
176. `weight_trend` **G** Weight with a smoothed line and a weekly rate. "Am I gaining or losing?"
177. `body_front_back` **M** Two figures to mark a spot on front or back. "Where does it hurt?"
178. `pain_log` **M** Days as dots, sized by what I reported. "Is my shin getting better?"
179. `injury_timeline` **M·G** Training bars with the reported injury period shaded. "What led up to it?"
180. `steps_day` **G** Steps per hour as columns with the goal as a line. "When did I move today?"
181. `sitting_blocks` **G** The day as a strip, long sitting stretches in black. "How long did I sit without a break?"
182. `breath_rate` **G** Breathing rate over two weeks with the usual band. "Is my breathing rate raised?"
183. `heart_day` **G** Heart rate over 24 hours with activities marked. "What did my heart do today?"
184. `recovery_days_left` **G** A row of days, the ones still needed for recovery filled. "When am I fit again?"
185. `vo2max_ladder` **G** My value on a ladder of ranges. "How good is my VO2max?"
186. `load_balance` **G** Short-term against long-term training as two bars with a ratio. "Am I doing too much too soon?"
187. `return_plan` **M** Steps back after illness with the current one marked. "How do I start again after the cold?"
188. `baseline_shift` **G** The old and the new normal as two bands. "Has my resting heart rate dropped for good?"

## 10. Plan and goals (22)

189. `today_card` **M** Today's session with warm-up, main part, cool-down in three lines. "What do I do today?"
190. `tomorrow_card` **M·W** Tomorrow's session with the best time window. "What is on tomorrow?"
191. `plan_vs_done_week` **G·M** Seven days, planned as outline, done as fill. "Did I stick to the plan?"
192. `goal_thermometer` **G·M** Vertical bar rising towards a yearly goal. "How far to 2,000 km?"
193. `milestone_road` **G·M** A road with flags for reached and coming milestones. "What is my next milestone?"
194. `phase_blocks` **M** Training phases as blocks with the current one framed. "Which phase am I in?"
195. `taper_curve` **M** Planned volume dropping towards race day. "How does my taper look?"
196. `build_up_stairs` **G·M** Weekly volume as stairs with every fourth step lower. "How should I increase?"
197. `race_calendar` **M** Coming races as a row of dates with days remaining. "Which races are coming?"
198. `pace_bands` **G** Five training paces as labelled bands. "What are my training paces?"
199. `race_plan_strip` **M** The race distance as a strip with target pace per section. "How do I pace the race?"
200. `checklist` **M** Open and ticked boxes. "What do I need for race day?"
201. `packing_list` **M·W** Checklist that changes with the forecast. "What do I pack for the ride?"
202. `swap_suggestion` **M·W** Two days with an arrow between them. "Should I swap Thursday and Friday?"
203. `missed_session` **M·G** The gap in the week with what to do about it. "I skipped Tuesday, what now?"
204. `week_budget` **G·M** Hours spent and hours left as a divided bar. "How much is left this week?"
205. `goal_probability` **G·M** A bar from unlikely to likely with a marker. "Will I make 1:35?"
206. `what_if` **G·M** Two forecast lines for two choices. "What if I add a fourth run?"
207. `next_three` **M** The next three sessions as numbered lines. "What is coming up?"
208. `rest_week_flag` **G·M** Weeks as bars with the recommended easy week flagged. "When is my next easy week?"
209. `habit_tracker` **M** Rows of habits, seven tick boxes each. "How am I doing with strength and stretching?"
210. `season_review` **G·M** Goals of the year with a mark each. "Which goals did I reach?"

## 11. Weather and surroundings (18)

211. `hourly_strip` **W** Twelve hours with temperature and a rain column each. "What will the weather do today?"
212. `week_forecast` **W** Seven days with high, low and a symbol. "Which day is best for the long run?"
213. `rain_radar_bars` **W** The next two hours in five-minute rain bars. "Can I go out right now?"
214. `feels_like` **W** Temperature and felt temperature as two markers on a scale. "How cold does it feel?"
215. `wind_rose` **W** Wind strength by direction as spokes. "Where does the wind come from this week?"
216. `daylight_bar` **W** The day as a bar with dark, dusk and light. "How long is it light?"
217. `sun_times_year` **W** Sunrise and sunset over the year with today marked. "When can I run after work in daylight again?"
218. `best_window` **W·G** A day strip with one or two framed windows. "When should I train today?"
219. `heat_warning` **W** Temperature curve with the hot hours hatched. "When is it too hot?"
220. `ice_warning` **W** Night temperatures with the hours below zero marked. "Will it be slippery tomorrow morning?"
221. `clothing_figure` **W** A figure with the layers to wear named. "What do I wear?"
222. `headwind_route` **W·F** Route with the headwind sections drawn thick. "Where will the wind hit me?"
223. `pace_adjust` **W·G** Target pace corrected for heat, as two numbers. "How much slower in this heat?"
224. `rain_week_grid` **W** Seven days by four parts of the day, filled where it rains. "When is it dry this week?"
225. `air_quality` **W** A level bar with three ranges. "Is the air good enough for a run?"
226. `pollen` **W** Three small level bars for the main pollen types. "How bad is the pollen today?"
227. `uv_bar` **W** UV level over the day. "Do I need sunscreen for the ride?"
228. `weather_then` **W·G** The weather on the day of a past activity. "Was it the heat that slowed me down?"

## 12. Text, explanation and decision (22)

229. `yes_no` **G** One large word with one line of reason. "Should I train today?"
230. `verdict_three_reasons` **G** A headline and exactly three short reasons. "Why do you say that?"
231. `pros_cons` **G** Two columns with plus and minus signs. "What speaks for and against the race?"
232. `decision_tree` **G** Two or three questions with branches. "How do I decide tomorrow morning?"
233. `if_then` **G** A condition and what follows from it. "What if my heart rate is still up tomorrow?"
234. `quote_box` **–** A sentence set large in a frame. "Give me one thing to remember."
235. `definition` **–** A term, one sentence, and my own value. "What is cadence?"
236. `how_to_steps` **–** Numbered steps with a small drawing each. "How does a tempo run work?"
237. `myth_fact` **–** Two boxes, one crossed out. "Is it true that I should stretch before running?"
238. `one_thing` **G** A single sentence, centred, nothing else. "What matters most today?"
239. `summary_three_lines` **G** Three lines: good, bad, next. "Sum up my week."
240. `cause_chain` **G** Boxes linked by arrows. "Why am I so tired?"
241. `evidence_list` **G** A claim with the data behind it as small rows. "How do you know that?"
242. `confidence_note` **G** An answer with a bar for how sure the device is. "How sure are you?"
243. `caveat` **G** A small framed note on what the data cannot show. "What do you not know?"
244. `rule_of_thumb` **–** A short rule with my numbers put in. "How fast should I increase?"
245. `glossary_row` **–** Three terms with a line each. "What do these words mean?"
246. `formula` **G** A simple calculation written out with my values. "How did you get to that pace?"
247. `faq_card` **–** A question in bold and the answer below. "Why does my watch show that?"
248. `letter` **G** A few sentences addressed to me, signed by the device. "Tell me how my year was."
249. `headline_only` **G** One very large line, for across the room. "Just the answer."
250. `two_options` **G** Two framed choices with consequences. "Short and hard, or long and easy?"

## 13. Device states and interaction (18)

251. `thinking_dots` **–** Three dots growing in sequence. Shown while the answer is prepared.
252. `progress_bar_steps` **–** A bar with named stages. Shown while data is loaded.
253. `did_you_mean` **–** The understood question with an alternative. "Did you mean this week or last?"
254. `heard_text` **–** What the device understood, large. Shown right after speaking.
255. `not_understood` **–** A short apology and two example questions. Shown when the speech was unclear.
256. `button_hints` **–** The three buttons drawn with their current function. "What do the buttons do?"
257. `menu_list` **–** A list with one row framed, moved with the buttons. "What can I ask?"
258. `example_questions` **–** Six questions in a grid. Shown when idle for a long time.
259. `battery_low` **–** A battery outline with the remaining days. Shown by the device itself.
260. `update_running` **–** A progress ring with the version number. Shown during an update.
261. `setup_code` **–** A QR code and a short address. Shown in the setup portal.
262. `sync_status` **–** Sources with the time of the last fetch. "Is my data up to date?"
263. `error_card` **–** What failed, what still works, what happens next. Shown on errors.
264. `quiet_mode` **–** A nearly empty screen with only the time. Shown at night.
265. `page_dots` **–** Small dots showing more pages. "Is there more?"
266. `follow_up_offer` **–** Two suggested next questions under an answer. "What could I ask next?"
267. `remembered_note` **M** What the device has just stored. "Remember that my shin hurts."
268. `forget_confirm` **M** A note with a confirm and a cancel button. "Forget that again."

## 14. Motivation and fun (16)

269. `trophy_shelf` **G** A shelf with small cups for records. "What records do I hold?"
270. `personal_best_card` **G** Old and new best with the difference. "Was that a best time?"
271. `medal_row` **G** Medals for races of the year. "Which races did I do?"
272. `level_up` **G** A bar filling to the next level. "How far to the next 500 km?"
273. `fun_fact` **G** One surprising number from my data. "Tell me something I do not know."
274. `year_in_numbers` **G** Six large numbers in a grid. "Give me my year in review."
275. `around_the_world` **G** My distance as a share of a famous route. "How far along the Camino would I be?"
276. `stairs_climbed` **G** Height gained as floors of a tower. "How high have I climbed?"
277. `calories_as_food` **G** Energy used as slices of pizza. "What did I burn today?"
278. `first_time` **G** A card for something done for the first time. Shown by the device itself.
279. `comeback` **G** The break and the return as one line. "How is my comeback going?"
280. `consistency_award` **G** Weeks in a row as a growing chain. "How consistent am I?"
281. `earliest_latest` **G** The earliest and the latest start of the year. "When did I get up earliest for a run?"
282. `weather_hero` **G·W** The coldest, wettest and hottest activity. "What was my toughest weather?"
283. `this_day_in_history` **G** What I did on this date in earlier years. "What happened today?"
284. `cheer` **–** One large short word. Shown after a race.

## 15. Annotations and layout pieces (16)

These are not charts but parts that work inside or between the others.

285. `callout` **–** A text box with a line to a data point.
286. `bracket_compare` **–** Two brackets with the difference written between them.
287. `shade_weekends` **–** Light vertical bands behind any time chart.
288. `reference_person` **–** A second, dotted line for "you last year".
289. `zoom_inset` **–** A small enlarged cut-out of a chart.
290. `legend_inline` **–** Names written at the end of each line instead of a legend.
291. `footnote` **–** A small line under a chart for the source or a caveat.
292. `divider_label` **–** A horizontal rule with a word in it.
293. `icon_row` **–** Small drawn symbols for sports, to use in lists and calendars.
294. `badge` **–** A small framed word such as NEW or RECORD, to place on any element.
295. `two_page` **–** An answer split over two screens, changed with a button.
296. `sidebar_note` **–** A narrow column for a remark beside a chart.
297. `key_value_rows` **–** Label on the left, value on the right, dotted line between.
298. `caption` **–** A short line directly under an element.
299. `empty_state` **–** A placeholder for a field without data, with the reason.
300. `stamp` **–** A rotated word across an element, such as DONE or SKIPPED.
