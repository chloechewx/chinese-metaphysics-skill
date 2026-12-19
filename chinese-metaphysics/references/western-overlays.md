# Reading houses, relationships and transits

Start with the user's question. State one observation that they can check in the chart, explain what it could mean in ordinary language, then offer a specific situation where they can test the idea. Do not assume the example has happened. Ask what fits. Give more weight to what the person tells you than to a symbolic interpretation.

## Houses

The planet suggests a need or activity, its sign suggests a style, and its house names an area of life. Name the house system used. Read the planet's `house` field. A cusp is the beginning of a house. An empty house is still an area of life. Avoid inferring absence of children, relationships or career from it.

| House | Look at | A question worth asking |
|---|---|---|
| 1 | First impressions and initiative | Who tends to start the conversation? |
| 2 | Money, possessions and personal priorities | Which expense feels worth protecting? |
| 3 | Everyday conversations, siblings and learning | Is it easier to learn by talking or by writing things down? |
| 4 | Home, roots and private life | What makes a shared space feel like home? |
| 5 | Play, creativity and romance | What would you enjoy doing together without a goal? |
| 6 | Routines, work and care | Who notices when a recurring task needs doing? |
| 7 | One-to-one commitments and agreements | What do you each think you agreed to? |
| 8 | Trust, intimacy and shared resources | Which decisions need two people to say yes? |
| 9 | Beliefs, travel and further study | Which experience made you reconsider a belief? |
| 10 | Public role, career and responsibility | What would you like colleagues to trust you with? |
| 11 | Friends, groups and long-term aims | What project would you like to share with others? |
| 12 | Solitude, rest and unseen work | When does time alone help you think? |

For example, Venus in Aries in house 7 might suggest showing affection directly by proposing plans. The other person might appreciate the initiative or want more room to choose. Ask how they respond when offered two options.

Placidus divides the time an ecliptic point spends above and below the horizon into thirds. The first and tenth cusps are the Ascendant and Midheaven. At polar latitudes the script omits unavailable Placidus houses and warns. Offer Whole Sign explicitly. It starts house 1 at 0° of the rising sign and advances one sign per house. The Midheaven can fall outside house 10. Use the same system for both people.

The calculator assigns a planet by tropical longitude, including the starting cusp and excluding the next. It flags distances under 0.1° from a cusp. A rounded birth time can move a cusp much farther. If given a time range, run each plausible time, check intermediate changes and describe which placements vary. Never mix results from different times into one chart.

## Synastry

Person A is the first birth and B is the partner. Say who is who once. In `western.synastry.aspects`, the first body belongs to A and the second to B. An orb is the distance from the exact angle. The five natal aspect limits also apply here. They are conventions, and different sites may include different contacts.

1. Choose a close contact relevant to the question. For communication consider Mercury, for reassurance the Moon, for affection Venus and for action Mars. Slow planet pairs alone often reflect similar birth years. Avoid turning them into personal claims.
2. Describe both perspectives. Look for a second contact that complicates the first when the data supports it. Avoid assigning blame or assuming gender, romance, consent, motives or a relationship outcome.
3. In `a_in_b`, look up A's planet in **B's** houses. In `b_in_a`, reverse the roles. Use only available directions. An overlay describes a possible setting for the interaction. It does not establish how someone feels.
4. Offer a practical conversation starter. Never use a percentage, compatibility verdict or prediction of marriage or separation. If either time is unknown, give separate date-only sign ranges and explain what a timed comparison would add.

## Planetary transits

Use `western.transits` for a specific local time and zone. State the date, time and zone. Check the original ISO offset in the JSON if a viewer converts dates to your computer's time zone. For “now”, check the actual clock. If only a date was supplied, ask for the intended time or agree on a clearly labelled snapshot. The Moon moves quickly. One instant cannot establish a whole day's pattern or the date of an exact pass.

- Read each pair as moving planet first, natal A point second. A transit house is a house of A's birth chart. If both people need a transit reading, run again with B as the first birth.
- Compare the moving theme with the natal need. For longer questions start with a slow planet contacting a personal point, then consider a quicker contact for immediate context. For a specific conversation, Mercury may be more useful than an unrelated slower pair. If nothing relevant is within 2°, say so.
- Applying means the orb is shrinking. Separating means it is growing. Retrograde describes apparent backward motion and can occur in either phase. The script estimates speed from positions an hour either side of the instant. Below 0.001° per day it marks stationary. Within 0.01° of exact it labels the phase near exact. These thresholds and the 2° filter are local choices.
- A planet can reverse direction. Do not promise an exact hit, a deadline, an event or a duration. For a period, state which instants were sampled and avoid claiming that the samples cover every pass.

## Worked example

Use the two births and transit in the skill's extended command. The short reflections in the output are starting points. Check the rows and tailor the response to the question.

**How can we make plans without talking past each other?** A's Jupiter forms a sextile to B's Mercury (about 0.02° from exact). A might suggest a bigger plan that helps B put an idea into words. A's Jupiter also squares B's Venus (about 0.14°). Enthusiasm about adding more activities could crowd out what B actually enjoys. A's Venus falls in B's seventh house of agreements, while B's Venus falls in A's first house of first impressions. Try asking each person to name one thing they want to do and one thing they would happily skip.

**What about that afternoon?** At noon in Singapore on 19 December 2026, moving Mars forms an applying trine to A's natal Mercury (about 0.48°). Mars is in A's twelfth house, associated with time alone. A might use a quiet moment to draft a proposal. Moving Mercury also squares natal Mars (about 1.52°, separating), so it may be worth checking whether a quick reply sounds more forceful than intended. This is a prompt to try, with no claim about how the conversation will go.

## Sources and limits

These original explanations draw on Cafe Astrology's [houses](https://cafeastrology.com/houses.html), [synastry](https://cafeastrology.com/synastry.html), [house overlays](https://cafeastrology.com/articles/synastryplanetsinhouses.html) and [transits](https://cafeastrology.com/transits.html). See [the natal guide](western.md) for sample charts and aspect conventions. The calculations can be compared to ephemerides. Interpretation remains a reflective practice. It cannot establish personality, predict events or replace professional advice.
