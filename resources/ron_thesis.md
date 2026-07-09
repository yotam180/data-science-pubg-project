BEN-GURION UNIVERSITY OF THE NEGEVTHE FACULTY OF HUMANITIES AND SOCIAL SCIENCESDEPARTMENT OF PSYCHOLOGY

ARE PEOPLE GOOD: PROPAGATION ANALYSIS OF PRO-SOCIAL NORMS IN VIDEO-GAMES

THESIS SUBMITTED IN PARTIAL FULFILLMENT OF THE REQUIREMENTS FOR THE MASTER OF ARTS DEGREE (M.A)

RON DULKINUNDER THE SUPERVISION OF: DR. MICHAEL GILEAD AND DR. YAKIR BERCHENKO

SEPTEMBER  2021
BEN-GURION UNIVERSITY OF THE NEGEVTHE FACULTY OF HUMANITIES AND SOCIAL SCIENCESDEPARTMENT OF PSYCHOLOGY

ARE PEOPLE GOOD: PROPAGATION ANALYSIS OF PRO-SOCIAL NORMS IN VIDEO-GAMES

THESIS SUBMITTED IN PARTIAL FULFILLMENT OF THE REQUIREMENTS FOR THE MASTER OF ARTS DEGREE (M.A)

RON DULKINUNDER THE SUPERVISION OF: DR. MICHAEL GILEAD AND DR. YAKIR BERCHENKO

Signature of student: _______________      Date: _11/09/2021___Signature of supervisor: _______________       Date: _11/09/2021___Signature of supervisor: _______________     Date: _22/09/2021_Signature of chairperson of the M.A committee: _______________             Date: _22/09/2021___

SEPTEMBER  2021
**Table of Contents**

**Abstract**
For years, social psychologists have wondered whether people are pre-disposed to be good. While previous research has shown the societal perks of being pro-social, the majority of research done in the field of game theory has argued that logically, individuals are better off fending for themselves. In this study, we aim to investigate and attempt to answer this question through a novel and modern approach, combining learning theories and big data science in the gaming environment.  Specifically, we drew on a game called “Player Unknown's Battleground" (PUBG), which is a team-based online multiplayer shooting game, to better understand the specific way in which pro-social behavior is propagated in games. In this context, pro-social behavior is defined as an action that aids the group, sometimes at the expense of the one behaving so.
To test the hypothesis that pro-social behavior spreads in video games, we collected data from over 600,000 games and over 20,000 new players in the game. We used a linear mixed model to estimate the effect of pro-social behavior as perceived and learned from teammates on the pro-social behavior exhibited by the player themselves.  Results showed a small and slow propagation effect among new players.  To verify this effect, we initiated a follow-up experiment in which our experimenters played with random players in either a pro-social or neutral manner. We then used a Bayesian between-subject t-test to analyze players’ behavior in consequent games. Results showed a small effect, significant only after a substantial amount of games.
These results suggest pro-social behavior spreads slowly and moderately among new players of the game. On this basis, the concept of propagation of pro-social behavior among players should be taken into account when conducting future research, or when designing a multiplayer video game.
**Introduction**
"Are people inherently good?'' is a long-time unanswered and fundamental question in the field of psychology in general, and social psychology in particular (Zimbardo & Franco, 2010). Throughout the years, several suggestions have been made regarding the core values and manners in which people are born with and act upon (Uzefovsky, Davidov, & Paz, 2019). However, research concerning this issue is hard to conduct, due to the vast social influences people are susceptible to during their lives (Bandura, Ross, & Ross, 1961). People learn how to behave and communicate in life in a way that is commonly agreed upon. People often view their inner desires or "Self" as ones that are not necessarily aligned with their behavior or "Social Self". Moreover, people do not always know their true desires or motives, making it hard to research and understand the core values that underlie their social persona (Epley & Eyal, 2019; Wilson & Dunn, 2004; Wilson, Laser, & Stone, 1982).
In the field of social psychology, good and bad are terms that are often discussed and referred to as pro-social and antisocial behavior. Generally, pro-social behavior contributes and aids the group, sometimes at the expense of the one behaving so, while anti-social behavior is a behavior that harms the group, often in a way that favors the one behaving so (Clarke, 2003). Experiments done in the field of game theory have shown that strategies that optimize outcomes for the individual are often antisocial and egocentric (Krueger, Heck, & Wagner, 2018). Having said that, humanity and society as a whole have shown time after time the positive outcomes of favoring pro-social behavior. Some have even claimed that culture and society was the initial fundamental step that separated human life from animals (Harari, 2015).
One way to address this classic question is through a specific context that is becoming increasingly more important nowadays. In recent decades, technology has made astounding progress, which influenced a variety of fields. With these technological advances, media in general, and electronic screens in particular have become a common sight in the family cell as well as in educational and social frameworks (Williams & Merten, 2011; Anderson, 2008). In line with the technological advancement of many fields such as communication, security, and work, games have also become more advanced, digital, and complex than ever. The monumental and widespread impact of digital gaming can be seen primarily in Western countries and especially in the United States, with 97% of American teenagers aged 12-17 playing digital video games (Lenhart, et al., 2008). Accordingly, as social psychologists, we should strive to understand the social interactions that occur not only in the real world but also in this unexplored virtual world.
In the literature, video games have been often described as very addictive and in some cases have been reviewed as means of escapism (Singla, Kaur, Sandhu, Kumar, & Goel, 2019). Studies have analyzed the broad gaming experience and have found, through several theories (such as the SDT), various several elements that compel players to keep playing these games. These elements are commonly divided into two categories, one is controlling and the other is informative. The controlling element refers to the external aspect of the reinforcement and describes how the reinforcement encourages the player to play solely to receive an achievement or a prize. The informative element, on the other hand, refers to the internal aspect of the reinforcement and functions as feedback through which the player can assess his or her ability to perform the activity (Ryan & Deci, Self-Determination Theory and the Facilitation of Intrinsic Motivation, Social Development, and Well-Being, 2000). Therefore, the player will tend to improve in the activity for the sake of his or her inner satisfaction which will encourage him to continue doing the activity (Burgers, Eden, Engelenburg, & Buningh, 2015; Ryan & Rigby, 2006; Ryan & Deci, 2000). New academic fields, such as gamification studies (Werbach, 2015), have been inspecting and researching such elements so that people would be able to apply them in other mediums (e.g. Internet sites or workers management).
Additionally, games generally, and video games particularly, are not confined by the rules and laws of society. This fact can lead people to act freely and follow their true nature, as there are little to no real-life retributions to their actions (Dibbell, 1998). Occasionally, this leads to video games being criticized by the media, stating that several individuals have blurred the lines between game and reality, leading to some violent actions allegedly influenced by video games (Markey, Ivory, Slotter, Oliver, & Maglalang, 2019). This also stands to show the immersion people can experience through a video game. As such, by observing and studying one's behavior in a game, we can assess and learn much about his personality and true self.
One way in which we think video games can answer the question "are people inherently good?" is through analyzing the propagation and the learning rate of pro-social behavior in games. By reviewing the structure and valence of these behaviors, we can approximate whether people tend to be more pro-social and "pass it along". Despite this being a very specific model of propagation and learning rate of pro-social norms, we believe that this analysis will shed light on the true face of people within society.
**        **The proposed research aims to shed light on the pattern and valence in which pro-social behavior propagate and spread throughout a video game environment. More particularly, this research will focus on pro-social behavior as experienced by players in the game "Player Unknown's Battleground" (PUBG; PUBG Corporation, 2019). PUBG is a player versus player shooter game in which up to one hundred players fight in what the video-games community calls "battle royale", a type of large-scale last-man-standing deathmatch where the winner is the last surviving player. The game enables players to play alone ("solo" matches), in groups of two ("duo" matches), or even groups of four ("squad" matches). The last person or team alive wins the match. Due to the social aspect of this research as well as the proposed question and hypothesis, this research will concentrate only on games involving teams of four players (i.e. squad matches). We hypothesize that pro-social behavior will indeed spread in the game and that players who observe their teammates being pro-social, will learn to behave in the same manner themselves.
**Experiment 1**
**Method**
One important note we took into consideration before starting the research is the fact that the game was first launched more than two years ago. Generally, most of the transmitted effects that spread and grow with time (e.g. diseases, behaviors, and more), eventually reach equilibrium (Driessche, 2017). This means that the effect that we might witness in the data could already be an evened-out effect. To locate and track a propagated effect, researchers usually create and observe a new event (e.g. rumor) and analyze the form and volume of the spread effect (Jin, Dougherty, Saraf, Cao, & Ramakrishnan, 2013). That means that we are facing two options; the first option is to track and analyze a newly launched game. This option is problematic due to the difficulty of accessing the aforementioned data. The second option we have, and the more feasible one, is to observe and analyze new players entering the game for the first time and observe whether pro-social or anti-social behaviors exhibited towards and by them grow in volume over time. This way we can observe not only the propagation effect of pro-social and anti-social behavior but also assess the speed and time it takes new players to join the game's equilibrium (i.e. act and behave in a consistent pattern throughout games)  and "learn" the social conduct of the game.
Using the PUBG.inc API service (PUBG Corporation, 2019), we were able to collect and store real-life game data and statistics of players and their matches over time. By reviewing the players' lifetime data, we were able to find new players that have 0-10 days of experience in the game. This way, we can assure that the data collected is from newly introduced players. By filtering these new players, we tracked the progress of their experience in the game, collected new lifetime data every day, and assessed their social behavior in the game. Players that played less than 10 games during the data collection phase were omitted. In addition, games that exceeded the players’ first 100 games were also excluded from the analysis.
We are specifically interested in the pro-social variable “revives''. The “revives” variable is the closest variable to match the definition of pro-social behavior. A player can use the “revive” action to resurrect a fellow team member who has fallen due to a significant loss of life. This action takes several seconds, which is considered a critical time-loss in the game. While reviving a team member, players become more vulnerable and are more likely to get hurt (mostly by the same enemy who shot the aforementioned team member), meaning that reviving is a pro-social behavior that is done at the expense of the player. Another less substantial variable concerning pro-social behavior is “assists”. This variable describes the number of times that a team member “finished the job” and killed an enemy that was already wounded by the player. This can be described as pro-social behavior, since getting an assist can mostly be achieved by cooperating with your team-member.
We followed participants' progress each day for a month (between the 21st of December, 2020 and the 21st of January, 2021) and collected data from matches they played in. Through the examination of the data, we tracked players' pro-social behavior (i.e. “revives”) as well as observed pro-social behavior from their teammates in the match. We then addressed the players’ opportunity for pro-social behavior by accounting for the players’ survival time and dividing the pro-social behavior and the observed pro-social behavior by the seconds the player survived in the game (i.e. “time survived” variable).
Generally, the basis of learning model theories is considered to have started with Rescorla & Wagner (1972), which used the logic that each individual has his own rate of learning for each criterion or subject. We adapted this learning theory model and adjusted it to fit our setting and environment. We have built a recursion formula to find the players' learning rate by taking into account the players expected pro-social behavior from their teammates and the actual amount of pro-social behavior observed:

$$
Expected_{(n)}=Expected_{(n-1)}+α(Observed_{(n-1)}-Expected_{(n-1)})
$$

This means that the expected amount of pro-social behavior after a game (i.e. “$Expected_{(n+1)}$”) is equal to the expected amount of pro-social behavior after the previous game (i.e. “$Expected_{(n)}$”) minus the difference between the amount of pro-social behavior expected and observed from teammates (i.e. “$Observed_{(n+1)}-Expected_{(n)}$”) multiplied by the learning rate of the new players (i.e. “$α$”). The optimal value of the expected pro-social behavior in the players’ first recorded game ($Expected_{(0)}$), as well as the optimal value of the players’ learning rate, were found by trial and error of fitting the best model.
We ran a linear mixed model analysis in R  using the lme4 package (Bates, Maechker, Bolker, & Walker, 2015) to generate the best-fitted predictive model of players’ pro-social behavior in the game throughout their games. We included the parameter that dictated if the players used the revive action, as the dependent variable and added fixed effects of the player’s behavior in the game, (e.g. performance in the game, miles walked. etc.), technical parameters of the game (e.g. map’s name, round’s duration. etc.), along with the expected and the observed behavior of the players’ teammates in the game. We included players as a random effect. Significance was calculated using the lmerTest package (Kuznetsova, Brockhoff, & Christensen, 2017), which applies Satterthwaite’s method to estimate degrees of freedom and generate p-values for mixed models.
**Results**
After excluding games due to our pre-assigned qualification boundaries, the final sample was consisted out of collected data from 672,456 games and from 21,456 new players playing “squad” group matches for up to 10 days, out of a total of 6,108,500 players-. As shown in table 1, the mean number of games each player played was 31.3 (*SD =* 19.6). Each player’s teammates had their data collected as well and the mean score of all teammates was calculated for each variable.
**Table 1***Descriptive statistics of behavior in the games*

|  | N | Mean | SD | Median |
| --- | --- | --- | --- | --- |
| Number of games | 21456 | 31.3 | 19.6 | 25 |
| Players’ Behavior |  |  |  |  |
| Damage dealt | 672456 | 209.0 | 250.3 | 125.1 |
| Time survived | 672456 | 847.1 | 535.0 | 803.4 |
| Used heals | 672456 | 2.0 | 3.3 | 1.0 |

The variables described here are the ones entailed in the best-fitted LMM model. “Time Survived” was measured in seconds. “Damage dealt” is the number of damage a player inflicted on enemy players in the game, out of a total of 100 points of hit damage for each player. “Used heals” is the number of times a player used a healing item on itself.
Only 67085 (0.1 %) of games had the players use over one assist action in them and only 27735 (0.04 %) of games had them use over one revive action in them. Due to the low variance in the number of assists and revives of players in games, we transformed the revives and assists variables to a simple binary variable (either the player did or didn’t revive/assist his teammates in the game).  The percentage of games in which the players and their teammates engaged in at least one pro-social behavior out of the total number of games is displayed in table 2.

**Table 2***Descriptive statistics of pro-social behavior of players and their teammates in the games*

|  | N | Percentage |
| --- | --- | --- |
| Number of games that players used: |  |  |
| Revives | 120837 | 17.96 % |
| Assists | 199729 | 29.7 % |
|  |  |  |
| Number of games that teammates used: |  |  |
| Revives | 181563 | 27.0 % |
| Assists | 255370 | 37.98 % |

Initially, we fitted various models to find the best-fitted model, subsequently finding the optimal value of the expected pro-social behavior in the players’ first recorded game (i.e. “$Expected_{(0)}$”) and the optimal value of the players’ learning rate (i.e. “$α$”). Figure 1 shows that the best-fitted model has had the lowest REML (residual maximum likelihood) criterion at convergence (*REML = *537,336.9). We found that according to the fitted model, players had no expectation for pro-social behavior in their first game ($Expected_{(0)}$*= *0) and the learning rate for this expectation, was relatively slow ($α$*=* 0.05).

**Figure 1**

To analyze the relationship between the fixed effect variables and players’ revives, linear mixed eﬀects models using residual maximum likelihood estimation were calculated with players and the game number as the random factor to account for the dependence of the repeated measures of each individual. We thus look at the result of our LMM model in table 3 that includes the newfound variable of expectations throughout players’ games. We found that there were significant main effects of expectation for revives (*beta =* 0.01,* t =* 16.65, *p <* .001), as well as the pro-social behavior of teammates as observed in the respective game for either revives (*beta =* 0.03,* t =* 23.37, *p <* .001) or assists (*beta =* 0.04,* t =* 42.64, *p <* .001). These effects reflect that players tend to make more revives when they expect their teammates to be pro-social (through a previously learned process) and when they verily observe their teammates making pro-social behavior (i.e. assists and revives).
**Table 3**
Table of Random and Fixed  Effects of the Best-fitted Model

|  | Variance | Std. Deviation | Std. Deviation | Correlation | Correlation |
| --- | --- | --- | --- | --- | --- |
| Random Effects (by Player): |  |  |  |  |  |
| (Intercept) | 0.003 | 0.06 | 0.06 |  |  |
| Game Number | <0.0001 | 0.001 | 0.001 | -0.58 | -0.58 |
| Residual | 0.13 | 0.36 | 0.36 |  |  |
|  | Estimate | Std. Error | df | t value | P-Value |
| Fixed Effects: |  |  |  |  |  |
| (Intercept) | 0.14 | 0.001 | 47310 | 112.51 | <0.001 |
| Game Number | -0.001 | 0.0001 | 5271 | -10.83 | <0.001 |
| Map Name - Desert | -0.01 | 0.001 | 318300 | -7.18 | <0.001 |
| Map Name - Dihor Otok | 0.01 | 0.002 | 371500 | 6.65 | <0.001 |
| Map Name - Savage | 0.02 | 0.001 | 307600 | 16.17 | <0.001 |
| Map Name - Summer Land | 0.04 | 0.002 | 312400 | 23.49 | <0.001 |
| Damage Dealt | 0.02 | 0.001 | 439000 | 41.51 | <0.001 |
| Time Survived | 0.07 | 0.001 | 628100 | 114.24 | <0.001 |
| Expected Revive (LR = 0.05, SE = 0) | 0.01 | 0.001 | 58330 | 16.65 | <0.001 |
| Heals | 0.04 | 0.001 | 669300 | 81.85 | <0.001 |
| Assists (Binary) | 0.05 | 0.001 | 672400 | 45.07 | <0.001 |
| Watched Assists (Binary) | 0.04 | 0.001 | 672100 | 42.64 | <0.001 |
| Watched Revives (Binary) | 0.03 | 0.001 | 672200 | 23.37 | <0.001 |

To understand the effects of expectation and learning rates on the players’ pro-social activity, we first need to look at the amount of pro-social behavior players view in the game. The mean percentage of players who view pro-social activities from their teammates is 27%. In figure 4 we can see that players view this behavior as soon as they join the game. The proportion of games in which a teammate uses the revive action stays relatively consistent throughout the experience in the game (i.e. amount of games played). By the logic of our best-fitted model, this means that players come with no expectation of pro-social behavior and then experience some pro-social behavior from their teammates.
**Figure 4**

If players view their teammates making pro-social activities, it means their expectations should adjust accordingly. In figure 5 we can see that indeed, players’ expectation adapts to the newly found activity, and increases throughout the experience in the game. This effect increases with time until it reaches equilibrium around the previously mentioned mean of watched pro-social behavior (i.e. 27%). This means that our model logically guesses the increase in people’s expectations throughout games and predicts a suitable equilibrium point for this expectation.
**Figure 5**

As previously mentioned in table 1, the increase in players’ expectation for pro-social activities was found predictive of players’ pro-social activity (*beta =* 0.01,* t =* 16.65, *p <* .001). Figure 6 shows that the increase of pro-social activities of players grows exponentially, relative to the players’ expectations. This means that people who are expecting to experience pro-social activities from their teammates, will in turn exhibit more pro-social activity themselves.

**Figure 6**

To reject the possibility that experience in the game was the predictor of pro-social behavior, and isolate the effect specific to the expectation variable, we looked at the effect of game number on the revives that players made. Figure 7 shows that the effect of the game progression on players pro-social behavior is non-existent at best (*beta =* -0.001,* t =* -10.83, *p <* .001). This means that we can strongly imply that the effect found cannot be attributed to game number, but more likely from the player’s expectation of pro-social behavior from their teammates.

**Figure 7**

Interestingly, in table 8 we also found a negative effect of time and experience (i.e. “game number”) on the amount of revives players have made individually. When inspecting the random effects in our model, we have a significant negative correlation between the game number and the revive action (*ρ** *= -0.58). This means that generally, players exhibit no significant growth in pro-social behavior as they gain experience, but in Addition, individually, players who exhibit more pro-social activity will be more likely to reduce their pro-social activity with time. Thus, each player’s individual effect slope of game number is negatively correlated to their revives intercept.

**Figure 8**

The results of the LMM show us that players most likely join the game with no expectation of pro-social behavior from their teammates. Upon receiving and watching teammates using the revive and assists actions, players learn that they two should behave in the same manner. We can see that there is a correlation between the players’ expectation of receiving revives, and their own use of the revive action.  Although this experiment reveals a lot of information about the nature and flow of the learning layout players go through in the game, we still have to note that these results are correlative and causative. To better test our hypothesis and to verify our previously found results, we pivoted our research towards a more experimental approach. This has led us to conduct our next experiment in which we tested the effect in our laboratory.

**Experiment 2**
**Method**
To assess and further examine the effects found in the previous experiment, we moved to a more experimental approach. The hypothesis that led the new experiment was that people who will experience pro-social behavior from their team-mates, will in turn become more pro-social to future team-members in the proceeding matches. Thus, in this experiment, 3 research assistants played with randomly assigned players. In each game, the 3 assistants were paired with a random player assigned by the game to form a single group. The research assistants were instructed to either play pro-socially with the players or in a neutral and non-interactive manner. In the pro-social condition, the assistants were instructed to interact constantly with the fourth player and use encouraging and reassuring phrases (e.g. “good job”, “nice try”, “let me help you”, etc.) as well as reviving, assisting, and landing gear, equipment, and weapons to the player. Contrastly, in the neutral condition, the assistants were instructed to not interact with the fourth player at all with neither actions nor verbal communications. Games that lasted less than 8 minutes were excluded from the analysis, as well as players who stopped playing after our intervention. The final sample consisted of 120 players (60 in each condition).
Using the PUBG.inc API service (PUBG Corporation, 2019), after each game, we reviewed players’ stored performance data. Stored data consists typically of two weeks worth of games with dependence on players' gaming habits. We then followed each player's performance for a month. The final sample consisted of matches played between the 19th of February, 2021 and the 7th of April, 2021) and all the performance data from players who played in these matches. Through the examination of the data, we tracked players' pro-social behavior (i.e. “revives”) before and after the match played with our research assistants.
To test our hypothesis, we have calculated the difference of the mean number of revives made by the player in games before and after our intervention in the match played with our assistants. we used a bayesian between-subject t-test for players’ difference of revives, assuming that out intervention will elicit greater difference than the control group. Due to the difference in the number of games played by each player in the game’s period (two weeks prior and following our intervention), we decided to conduct 4 tests. (1) The first test compares the amount of revives made between one game before and after the assistants’ match. This test will let us examine the direct and instant effect of pro-social behavior as experienced by the player. (2) The second test compares the amount of revives made between 10 games before and after the assistants’ match. (3) The third test compares the amount of revives made between the minimal number of games from whether before or after the assistants’ match. (4) The fourth test compares the amount of revives made between all games that were played before and after the assistants’ match.
**Results**
The results in table 5 show a significant effect in the test that compared the effect of pro-social behavior on the players' revive rate, before and after our intervention (*BF**10** *= 1.59, *t**(**111)** *= -1.79, *p* = 0.04).  In contrast to our assumption, this effect was not found when the test compared one game (*BF**10** *= 0.4, *t**(**111)** *= -0.77, *p* = 0.22), ten games (*BF**10** *= 0.89, *t**(111)** *= -1.42, *p* = 0.08), and all games (*BF**10** *= 1.27, *t**(111)** *= -1.65, *p* = 0.05).
**Table 5**
*Bayesian **between**-**subject t-test for revives as a function of games amount. *

|  | Bayes Factor10 | Student’s t | df | p |
| --- | --- | --- | --- | --- |
| One game | 0.4 | - 0.77 | 111 | 0.22 |
| Ten games | 0.89 | -1.42 | 111 | 0.08 |
| Minimum No. of games | 1.59 | -1.79 | 111 | 0.04* |
| All games | 1.27 | -1.65 | 111 | 0.05 |

Note H1 > H0
These results suggest that the effect of our intervention and the pro-social behavior on the player's amount of revives in consequent games is only significant after a substantial amount of games. Moreover, even after a substantial amount of games, the results show that this effect is small and it becomes insignificant again after more games.
**Conclusion**
In this experiment, we wanted to assess the propagation of pro-social behavior in video games. The incentive behind this idea was formed from a gaming theory that concludes that people feel freer and follow different rules than the regular social norms we experience in our lives (Barbaros, 2020). By focusing on such an environment and behavior, we can tap into the underlying desires and behaviors people want to experience in their lives (given the freedom from social norms and laws). By considering these assumptions, we can look at people’s behavior and pro-social norms in the game to understand people’s true inclination towards the propagation of pro-social norms. We thus conducted research that follows players and examines player’s pro-social behavior in the multiplayer game PUBG. With the help of PUBG.inc  and by combining psychological theories such as learning rate theory and statistical big data analyses and models such as linear mixed models, we successfully conducted an experiment that models the propagation and learning rate of pro-social behaviors and norms among PUBG players.
Our results indicate that players join the game with no expectation to receive any pro-social action from their teammates. In time and with exposure to pro-social behavior activity from their team, people learn to adjust their expectations and to expect pro-social behavior that generally matches the current norm and magnitude of pro-social behavior (at the time of conducting the experiment, about 17 percent). With the increase in players' expectation of pro-social aimed towards them, we found a significant matching increase in lesser volumes in the players' own pro-social behavior. We found that the increase in players’ pro-social behavior could not have been attributed to time as the effect of time on player’s pro-social behavior was negative or non-existent at best. This finding points out that propagation of pro-social behavior in the game might exist. Furthermore, this can explain the flow of events in which this propagation spreads (i.e players come with no expectation for pro-social behavior, and through experience change their own behavior positively).
To further examine and validate our findings we conducted another experiment with a more experimental approach and design. In this experiment 3 research assistants played in a group with a random fourth player in either a pro-social manner or a neutral and non-social manner. In this between-subject experimental design, the difference between the pro-social behavior before and after the match was compared between the two groups. Results show that there is a small effect between the pro-social and the neutral groups. This effect emerges only after a considerable time has passed from our intervention, which validates and confirms our previous findings which found a significant slow and small effect of propagation of pro-social norms in the game.
The effect of people entering the game with no expectation of pro-social behavior towards them is surprising as previous researchers have pointed out that this expectation should exist naturally (Jensen, Vaish, & Schmidt, 2014; Prochazka & Vaculik, 2011). In contrast to that, the effect of people becoming more pro-social through learning and viewing other people is a well-documented phenomenon in psychological research (Hoorn, Dijk, Meuwese, & Rieffe, 2014; Foulkes, Leung, Fuhrmann, Knoll, & Blakemore, 2017).
This effect of people learning and adapting to their new environment, whether digital or physical, through social observation and social interaction (i.e. social learning) was primarily researched by Bandura (Bandura, Ross, & Ross, 1961; Bandura, Ross, & Ross, 1963). Bandura abandoned the psychoanalytic approach, and instead emphasized the cognitive and information-processing capacities that mediate human social behavior. Other researchers took Bandura’s and other ideas and researched them in the digital world . Our research, as well as other research mentioned in this paragraph, is crucial to our understanding of human social behavior.
Although the effect found in the logistic LMM model was significant and robust over a very large sample, we should take this result with a grain of salt. The found effect in our model was considerably small in comparison with other predictors. We can see in our table that other predictors such as the map the players play in or the amount of heals the players made on themselves were much better predictors of the players’ pro-social behavior. We even found that players' current experience in the round and watched behavior from their teammates were much better indicators of pro-social behavior than the players’ own built expectation and learning experience of pro-social behavior in the game. When we look at our results from our experimental research, we find a similar result with matching reservations. The comparison amongst our four time ranges resulted in only a single significant effect which was yet again small-sized in its effect. This of course might be the result of a small sample or an overly mild intervention on our sample of players. Another point that should be taken into consideration is the time stamp we chose for this experiment. In both the LMM model and the experimental phase of our research we chose a period of a month to assess the effect of the propagation of pro-social behavior, and both months were collected close to each other. A historic artifact to our validity such as the COVID-19 pandemic or any other major event that occurred during those months might have had a huge implication on our data.
To fix these setbacks and make better future research, we suggest enlarging our sample size and to lengthen the period of our data collection phase. We believe that through these enlargements, we might find a more concrete and better representation of the true effect of the propagation of pro-social behavior amongst PUBG players. Another way we can improve our research is by involving other games that are similar in their characteristics to PUBG. We believe that by expanding our reach and using games with a clear and distinct pro-social variable measured in the game, we can better understand the expectation, social behavior, and propagation of social behaviors, in video games. In addition to expanding our field's reach, we should also expand our view and the selection of relevant parameters. In future research and with the right game and the right data collected from it, we can assess the propagation of other social behaviors such as anti-social and responsive or non-responsive behaviors. Other more complex behaviors such as mentalization, intersubjectivity, and cooperative processes should also be calculated and studied in future research. In this way, we can broaden our understanding of intersubjective relations between players and maybe even people in general.
Fields of research, concerning virtual gaming or gaming in general, should benefit from the findings discovered in this paper. The idea that a player comes with no expectation of pro-social behavior and with time slowly becomes pro-social, might incentivize gaming companies to put emphasis on the instruction and exposure of pro-social behavior to new players. Even more so, by analyzing and focusing on social behaviors in games, companies can calculate and predict the behavior of their players as well as to interpose and manipulate the norms in their games. Further research in the field might seek to expand the insights on these manipulations, and predict what can incentivize players to learn social norms faster or how to manipulate players’ first-time expectations.
This research could contribute not only to the field of virtual gaming or gaming in general but also expands onto the field of social psychology and gives us a glimpse upon human social interaction and behavior. Learning rate theories as well as other theories concerning the spread of social norms can use these findings and analyses as a guideline or methodology for their own individual fields. The same methodology can be used on any well-organized and documented data set, and can achieve very interesting conclusions by applying said analyses.   The finding themselves can contribute to social psychologists’ understanding of the real effect that can be found in the world. These findings might shatter the illusion that is often perceived in the field of psychology (that effects are mostly big, fast, and robust), and show that real-life effects, when controlled over millions of data points, are hard to find and are mild in size. Although these results are confined deep inside the world of gaming, research has found that pro-social behavior in games translated to pro-social behavior in real-life (Harrington & O'Connell, 2016; Gentile, et al., 2009) making this paper very relevant to our field.
We hope that this multi-disciplinary project will set an example and serve as a stepping stone for much future research. This project has covered only a fragment of the great potential and influence gaming, big-data. Social psychology and the integration between all can have on our understanding of human social behavior.  Although our found effects are small in size, the contribution of our methodology and the knowledge created here can be of great use to other researchers.

** **

**Appendices **
**Appendix 1 – Matches Variables**
*assists* - Number of enemy players this player damaged that were killed by teammates.
*boosts* - Number of boost items used.
*createdAt* - Time this match object was stored in the API.
*damageDealt* - Total damage dealt. Note: Self-inflicted damage is subtracted.
*DBNOs* - Number of players knocked due to loss of life.
*deathType* - The way by which this player died, or alive if they didn't.
*duration* - Length of the match measured in seconds.
*headshotKills* - Number of enemy players killed with headshots.
*heals* - Number of healing items used.
*gameMode* - Game mode played (solo/duo/squad).
*killPlace* - This player's rank in the match based on kills.
*killStreaks* - Total number of kill streaks.
*kills* - Number of enemy players killed.
*mapName* - Name of the map in which players played in, in the match.
*name* - PUBG IGN of the player associated with this participant.
*playerId* - Account ID of the player associated with this participant.
*rank* - This Team's final placement in the match.
*revives* - Number of times this player revived teammates.
*rideDistance* - Total distance traveled in vehicles measured in meters.
*roadKills* - Number of kills while in a vehicle.
*swimDistance* - Total distance traveled while swimming measured in meters.
*teamId* - An arbitrary ID assigned to this team.
*teamKills* - Number of times this player killed a teammate.
*timeSurvived* - Amount of time survived measured in seconds.
*vehicleDestroys* - Number of vehicles destroyed.
*walkDistance* - Total distance traveled on foot measured in meters.
*weaponsAcquired* - Number of weapons picked up by this player.
*winPlace* - This player's final placement in the match.
** **

**Appendix 2 – Lifetime Variables**
*assists* - Number of enemy players this player damaged that were killed by teammates.
*boosts* - Number of boost items used.
*dBNOs* - Number of enemy players knocked due to loss of life.
*dailyKills* - Number of kills during the most recent day played.
*damageDealt* - Total damage dealt. Note: Self-inflicted damage is subtracted.
days – Total of days played in the game.
*dailyWins* - Number of wins during the most recent day played.
*gameMode* - Game mode played (solo/duo/squad).
*headshotKills* - Number of enemy players killed with headshots.
*heals* - Number of healing items used.
*kills* - Number of enemy players killed.
*longestTimeSurvived* - Longest time survived in a match.
*losses* - Number of matches lost.
*maxKillStreaks* – Highest total number of kill streaks.
*mostSurvivalTime* - Longest time survived in a match.
*name* - PUBG IGN of the player associated with this participant.
*playerId* - Account ID of the player associated with this participant.
*revives* - Number of times this player revived teammates.
*rideDistance* - Total distance traveled in vehicles measured in meters.
*roadKills* - Number of kills while in a vehicle.
*roundMostKills* - The highest number of kills in a single match.
*roundsPlayed* - Number of matches played.
*suicides* - Number of self-inflicted deaths.
*swimDistance* - Total distance traveled while swimming measured in meters.
*teamKills* - Number of times this player killed a teammate.
*timeSurvived* - Total time survived.
*top10s* - Number of times this player made it to the top 10 in a match.
*vehicleDestroys* - Number of vehicles destroyed.
*walkDistance* - Total distance traveled on foot measured in meters.
*weaponsAcquired* - Number of weapons picked up.
*weeklyKills* - Number of kills during the most recent week played.
*weeklyWins* - Number of kills during the most recent week played.
*wins* - Number of matches won.
**Appendix 3 – Important Links**
Git - https://github.com/RonDulk/PUBG_data_collection
OSF - https://osf.io/xm4kj/
PUBG’s Terms of Service - https://www.pubg.com/terms-of-service/
PUBG’s Privacy Policy - https://www.pubg.com/privacy/
PUBG’s Global Account & Website Terms of Service - https://www.pubg.com/en-us/tos-website/

**Acknowledgments**
We thank Dr. Uri Hertz (The Hebrew University of Jerusalem) for providing help in building our learning models as well as his intake on the subject of behavior learning. We thank Or Sadon, Yoav Weller, Guy Nemni, and Lida Yaes for their assistance in carrying out our experiment and analyzing it. We thank PUBG inc.  for providing us with all the useful data that made this thesis a reality. We thank Meidar Shloosh for providing us with all the code script that helped us gather and organize our data from the PUBG API (2019).

**תקציר**
מזה שנים שפסיכולוגים חברתיים עוסקים בשאלה "האם אנשים מטבעם נוטים להיות טובים?". בעוד שמחקרים קודמים הציגו את ההיבטים החיוביים שיש להתנהגות פרו-חברתית על החברה, רוב המחקרים שנעשו בתחום תורת המשחקים הציגו תמונה נגדית הגורסת כי על בסיס השכל הישר, על האדם לתעדף את עצמו על פני אחרים. במחקר זה, אנו שואפים לחקור ולענות על שאלה זו באמצעות גישה מקורית ומודרנית, המשלבת תיאוריות למידה ומדעי נתונים בסביבת משחקי הוידאו. באופן ספציפי, פנינו למשחק בשם Player Unknown's Battleground" (PUBG)", שהוא משחק ירי מרובה משתתפים ומקוון, בכדי להבין טוב יותר את הדרך שבה התנהגות פרו-חברתית מתפשטת במשחקי הוידאו. במחקר הנוכחי התייחסנו להתנהגות פרו-חברתית כפעולה אשר מטרתה היא סיוע לכלל, גם במידה והתנהגות זו עלולה לבוא על חשבון האדם המבצע אותה.
בכדי לבדוק את ההשערה כי התנהגות פרו-חברתית מתפשטת במשחקי וידאו, אספנו נתונים ממעל 600,000 משחקים של למעלה מכ-20,000 שחקנים חדשים במשחק. השתמשנו במודל לינארי מעורב בכדי להעריך את ההשפעה של התנהגות פרו-חברתית כפי שהיא נתפסת ונלמדת מחברי הקבוצה על ההתנהגות הפרו-חברתית שהציג השחקן. התוצאות חשפו אפקט התפשטות קטן ואיטי בקרב שחקנים חדשים. בכדי לאמת את האפקט שנמצא, פיתחנו ניסוי המשך בו הנסיינים שלנו שיחקו עם שחקנים אקראיים במשחק באופן פרו-חברתי או ניטראלי. השתמשנו במבחן t בייסיאני בין-נבדקי בכדי לנתח את התנהגות השחקנים במשחקים העוקבים. התוצאות חשפו השפעה קטנה, אשר נהיית מובהקת רק לאחר כמות ניכרת של משחקים.
תוצאות אלו מצביעות על התנהגות פרו-חברתית שמתפשטת באופן איטי ומתון בקרב השחקנים החדשים במשחק. על בסיס ממצאים אלו, אנו ממליצים להשב את תשומת הלב ולהעלות למודעות את נושא ההתפשטות של התנהגות פרו-חברתית בקרב שחקנים בעת ביצוע מחקר עתידי, וכן בעת עיצוב משחקי וידאו מרובי משתתפים.
**תוכן עניינים**

אוניברסיטת בן- גוריון בנגבהפקולטה למדעי הרוח והחברההמחלקה לפסיכולוגיה

האם בני אדם טובים מיסודם: ניתוח התפשטותן של נורמותפרו-חברתיות במשחקי מחשב

חיבור זה מהווה חלק מהדרישות לקבלת התואר "מוסמך למדעי הרוח והחברה" (M.A)

מאת: רון דולקיןבהנחיית: ד"ר מיכאל גלעד וד"ר יקיר ברצ'נקו

חתימת הסטודנט: _____________________          תאריך : _11/09/2021____חתימת המנחה:  ______________________          תאריך : _11/09/2021____חתימת המנחה:  ______________________           תאריך : _22/09/2021___חתימת יו"ר המ"א המחלקתי: ____________                                    תאריך : _22/09/2021____

ספטמבר, 2021
אוניברסיטת בן- גוריון בנגבהפקולטה למדעי הרוח והחברההמחלקה לפסיכולוגיה

האם בני אדם טובים מיסודם: ניתוח התפשטותן של נורמות פרו-חברתיות במשחקי מחשב

חיבור זה מהווה חלק מהדרישות לקבלת התואר "מוסמך למדעי הרוח והחברה" (M.A)

מאת: רון דולקיןבהנחיית: ד"ר מיכאל גלעד וד"ר יקיר ברצ'נקו

ספטמבר, 2021אלול, תשפ"ט