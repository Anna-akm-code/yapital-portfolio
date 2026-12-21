"""Human-curated reading notes. A DOI identifies the work; notes are not quotations."""

# title match, observation, scope limit. Keep the counterevidence in each passage.
NOTES = {
    "10.23986/afsci.72359": (
        "different fertilization practices",
        (
            "In southern Finland, Evers studied carrots in 1985 and 1986. Average total "
            "sugars were 7.8% and 6.7% of fresh weight respectively. The organic and "
            "conventional carrots had similar sugar content but different taste ratings."
        ),
        (
            "Taste results were indicative. Sugar content alone cannot establish perceived "
            "sweetness. This trial does not isolate a national soil or climate effect."
        ),
    ),
    "10.23986/afsci.72611": (
        "soil compactness",
        (
            "In southern Finland, Pietola studied carrots on fine sand, clay and mull. "
            "Compaction restricted root growth in clay, but sugar and carotene levels were "
            "maintained or sometimes slightly higher in more mature carrots."
        ),
        (
            "Root chemistry and growth are not a taste panel. Soil compaction is distinct "
            "from soil type."
        ),
    ),
    "10.1002/jsfa.5548": (
        "genotype, soil type",
        (
            "In a carrot trial comparing soil types, peat-grown carrots received the "
            "highest sweetness scores and low bitterness scores. Variety affected most "
            "sensory attributes. Year and variety outweighed soil type and fertilisation "
            "across quality attributes."
        ),
        (
            "This is not a Finland-wide comparison. It does not show that Finnish soil "
            "generally makes vegetables sweeter."
        ),
    ),
    "10.1080/14620316.1998.11510975": (
        "effect of temperature on sensory quality",
        (
            "In controlled carrot experiments, growing at 9 and 12 degrees Celsius "
            "enhanced perceived sweetness and juiciness. Growing temperature influenced "
            "sensory attributes."
        ),
        (
            "The treatments were growing temperatures, not refrigeration after harvest or "
            "a comparison between countries."
        ),
    ),
    "10.1016/s0963-9969(98)00027-1": (
        "sensory profiling of carrots",
        (
            "A trained panel assessed carrots grown over two years across Norway. Northern "
            "sites were associated with sweet taste and juiciness. Southern sites had "
            "stronger colour and flavour intensity."
        ),
        (
            "Latitude combines multiple growing conditions. The sites were in Norway, not "
            "Finland. Flavour intensity and sweetness differ."
        ),
    ),
    "10.1016/j.foodchem.2015.09.049": (
        "growth temperature affects sensory quality",
        (
            "Swede roots grown at 9 degrees Celsius were associated with sweetness, "
            "crispness and juiciness. Warmer growth produced different sensory profiles."
        ),
        (
            "This is evidence about one root vegetable in a temperature experiment. It "
            "does not establish a Finnish advantage."
        ),
    ),
    "10.1002/jsfa.8562": (
        "high latitude light conditions",
        (
            "A controlled study of swede roots found that long periods of photosynthetic "
            "light with a 24-hour photoperiod could increase sweetness and reduce "
            "bitterness relative to short days."
        ),
        (
            "Light duration is distinct from growing temperature. Results for swedes "
            "cannot be assumed for all vegetables or all Finnish farms."
        ),
    ),
}
LUKE_ITEM = "1c645447-b700-4eb0-b774-021d7e93b587"
