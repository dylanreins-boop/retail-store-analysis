"""BIO 202 practice-exam question bank.

Covers the four modules on the BIO202 Final Study Guide: the respiratory,
digestive, urinary (with acid-base balance) and reproductive systems.

The bank holds more questions than any single exam uses, so each attempt draws
a different balanced subset with shuffled answer choices. Every question
carries its own hint.
"""

from __future__ import annotations

import random
from typing import Dict, List

Question = Dict[str, object]

TOPIC_RESP = "Respiratory System"
TOPIC_DIG = "Digestive System"
TOPIC_URIN = "Urinary System & Acid-Base Balance"
TOPIC_REPRO = "Reproductive System"

BANK: List[Question] = []


def Q(topic: str, question: str, answer: str, distractors: List[str], hint: str,
      explanation: str) -> None:
    BANK.append(
        {
            "topic": topic,
            "question": question,
            "answer": answer,
            "options": [answer] + list(distractors),
            "hint": hint,
            "explanation": explanation,
        }
    )


# ===========================================================================
# Module 4 — Respiratory System (Ch. 22)
# ===========================================================================

Q(
    TOPIC_RESP,
    "Where does the exchange of gases take place in the respiratory system?",
    "In the alveoli of the lungs",
    ["In the bronchioles", "In the trachea", "In the nasal cavity"],
    "Gas exchange needs the thinnest possible barrier and a huge surface area.",
    "Gas exchange occurs across the respiratory membrane of the **alveoli** — simple squamous "
    "alveolar cells fused to capillary endothelium. Everything upstream (nose through "
    "bronchioles) is the conducting zone, which only moves and conditions air.",
)

Q(
    TOPIC_RESP,
    "The cartilaginous C rings of the trachea are open on the **posterior** side. Why?",
    "So the esophagus, which lies directly behind the trachea, can expand as a bolus of food passes",
    [
        "So the trachea can collapse during forced exhalation",
        "To allow the vocal cords to vibrate freely",
        "To let blood vessels pass through the tracheal wall",
    ],
    "Think about what organ sits immediately behind the trachea.",
    "The open (posterior) side of each C ring is closed by the trachealis muscle and faces the "
    "**esophagus**. This lets the esophagus bulge into that space during swallowing, while the "
    "rigid cartilage on the other sides keeps the airway permanently open.",
)

Q(
    TOPIC_RESP,
    "Which structures belong to the **upper** respiratory tract?",
    "Nose, nasal cavity, paranasal sinuses, and pharynx",
    [
        "Larynx, trachea, bronchi, and lungs",
        "Trachea, bronchioles, and alveoli",
        "Pharynx, larynx, and alveolar ducts",
    ],
    "The dividing line is at the larynx — everything above it is 'upper'.",
    "The **upper** respiratory tract is the nose, nasal cavity, paranasal sinuses and pharynx. "
    "The **lower** tract begins at the larynx and continues through the trachea, bronchi, "
    "bronchioles and lungs.",
)

Q(
    TOPIC_RESP,
    "List, in order, the structures air passes through during inspiration.",
    "Nasal cavity → pharynx → larynx → trachea → primary bronchi → bronchioles → alveoli",
    [
        "Nasal cavity → larynx → pharynx → trachea → bronchioles → primary bronchi → alveoli",
        "Nasal cavity → pharynx → trachea → larynx → primary bronchi → alveoli → bronchioles",
        "Pharynx → nasal cavity → larynx → primary bronchi → trachea → bronchioles → alveoli",
    ],
    "The larynx (voice box) sits between the pharynx and the trachea, and bronchi always branch before bronchioles.",
    "Air travels: nasal cavity → pharynx (naso-, oro-, laryngopharynx) → larynx → trachea → "
    "primary bronchi → secondary/tertiary bronchi → bronchioles → terminal bronchioles → "
    "alveolar ducts → **alveoli**. The order narrows steadily from conducting to respiratory zone.",
)

Q(
    TOPIC_RESP,
    "How many lobes does each lung have, and which lung has the cardiac notch?",
    "Right lung has 3 lobes, left lung has 2 lobes; the cardiac notch is in the left lung",
    [
        "Right lung has 2 lobes, left lung has 3 lobes; the cardiac notch is in the right lung",
        "Both lungs have 3 lobes; the cardiac notch is in the right lung",
        "Right lung has 3 lobes, left lung has 2 lobes; the cardiac notch is in the right lung",
    ],
    "The heart sits slightly left of midline, so the left lung has to make room for it.",
    "The **right** lung has three lobes (superior, middle, inferior); the **left** has two "
    "(superior, inferior) plus the **cardiac notch**, an indentation that accommodates the heart.",
)

Q(
    TOPIC_RESP,
    "What is the serous membrane covering the lungs called, and what are its two layers?",
    "The pleura — visceral pleura on the lung surface and parietal pleura lining the thoracic wall",
    [
        "The pericardium — visceral and parietal layers",
        "The peritoneum — visceral and parietal layers",
        "The pleura — mucosal and submucosal layers",
    ],
    "'Visceral' always means touching the organ; 'parietal' always means lining the cavity wall.",
    "The **pleura** has a visceral layer bonded to the lung and a parietal layer lining the "
    "thoracic cavity. Serous fluid between them reduces friction during breathing and its "
    "surface tension holds the lung against the chest wall.",
)

Q(
    TOPIC_RESP,
    "What is the function of **Type I pneumocytes** (Type I alveolar cells)?",
    "They form the extremely thin simple squamous wall of the alveolus where gas exchange occurs",
    [
        "They secrete surfactant to reduce surface tension",
        "They phagocytize dust and debris in the alveoli",
        "They secrete mucus that traps inhaled particles",
    ],
    "Type I cells are structural — they make the barrier itself as thin as possible.",
    "**Type I pneumocytes** are simple squamous cells forming ~95% of the alveolar surface. "
    "Their thinness is what makes rapid diffusion of O₂ and CO₂ possible. (Type II cells make "
    "surfactant; alveolar macrophages do the phagocytosis.)",
)

Q(
    TOPIC_RESP,
    "What is the function of **Type II pneumocytes** (Type II alveolar cells)?",
    "They secrete pulmonary surfactant",
    [
        "They form the thin gas-exchange surface of the alveolus",
        "They transport oxygen directly into the capillaries",
        "They produce the C-shaped cartilage rings",
    ],
    "These cuboidal cells are the alveolus's secretory cells.",
    "**Type II pneumocytes** (septal cells) are cuboidal cells that secrete **surfactant**, the "
    "lipid-protein mixture that lowers alveolar surface tension.",
)

Q(
    TOPIC_RESP,
    "Why is surfactant important?",
    "It reduces surface tension in the alveoli, preventing them from collapsing during exhalation",
    [
        "It increases surface tension so alveoli can recoil more forcefully",
        "It carries oxygen from the alveoli into the blood",
        "It traps inhaled dust particles so they can be swallowed",
    ],
    "Water lining the alveoli pulls their walls inward — surfactant counteracts that pull.",
    "Without **surfactant**, the surface tension of the watery alveolar film would collapse the "
    "alveoli at the end of each exhalation. Surfactant lowers that tension, keeps alveoli open, "
    "and reduces the work of breathing. Premature infants lacking it develop respiratory distress syndrome.",
)

Q(
    TOPIC_RESP,
    "What is the difference between **external** and **internal** respiration?",
    "External respiration is gas exchange between alveoli and blood; internal respiration is gas exchange between blood and body tissues",
    [
        "External respiration is breathing in; internal respiration is breathing out",
        "External respiration is gas exchange in the tissues; internal respiration is gas exchange in the lungs",
        "External respiration is cellular ATP production; internal respiration is ventilation",
    ],
    "'External' is at the body's interface with outside air — the lungs.",
    "**External respiration** = O₂ into blood and CO₂ out of blood at the **alveoli**. "
    "**Internal respiration** = O₂ into cells and CO₂ into blood at the **tissues**. "
    "Ventilation (inhalation/exhalation) is the mechanical movement of air, a separate process.",
)

Q(
    TOPIC_RESP,
    "Define **tidal volume**.",
    "The volume of air moved into or out of the lungs during one normal, quiet breath",
    [
        "The maximum volume of air that can be exhaled after a maximum inhalation",
        "The volume of air remaining in the lungs after a maximal exhalation",
        "The total volume the lungs can hold when maximally inflated",
    ],
    "'Tidal' describes the ordinary in-and-out of relaxed breathing, about 500 mL.",
    "**Tidal volume** (~500 mL) is one quiet breath. **Vital capacity** is the maximum you can "
    "exhale after a maximum inhalation, and **residual volume** (~1200 mL) is what stays behind "
    "after the hardest possible exhalation.",
)

Q(
    TOPIC_RESP,
    "Define **residual volume**.",
    "The air that remains in the lungs even after a maximal forced exhalation",
    [
        "The air moved during one quiet breath",
        "The maximum air that can be exhaled after a maximal inhalation",
        "The extra air that can be inhaled beyond a normal tidal inhalation",
    ],
    "This is the volume you can never voluntarily push out — it keeps the alveoli from collapsing.",
    "**Residual volume** (~1200 mL) cannot be exhaled and cannot be measured by spirometry. It "
    "keeps alveoli partially inflated so gas exchange continues between breaths.",
)

Q(
    TOPIC_RESP,
    "What instrument is used to measure respiratory volumes?",
    "A spirometer",
    ["A sphygmomanometer", "A stethoscope", "An ophthalmoscope"],
    "The measurement is called spirometry.",
    "A **spirometer** measures respiratory volumes and capacities. (A sphygmomanometer measures "
    "blood pressure.) Note that residual volume cannot be measured this way — it must be "
    "estimated indirectly.",
)

Q(
    TOPIC_RESP,
    "How is most oxygen carried from the alveoli to the rest of the body?",
    "Bound to hemoglobin inside red blood cells as oxyhemoglobin (about 98%)",
    [
        "Dissolved in the plasma (about 98%)",
        "As bicarbonate ions in the plasma",
        "Bound to plasma proteins such as albumin",
    ],
    "Oxygen is poorly soluble in water, so it needs a carrier molecule.",
    "About **98%** of oxygen travels bound to the iron of **hemoglobin** as oxyhemoglobin; only "
    "~2% dissolves in plasma. Bicarbonate is how CO₂ travels, not O₂.",
)

Q(
    TOPIC_RESP,
    "What are the three ways carbon dioxide is transported from the tissues to the lungs?",
    "As bicarbonate ions in plasma (~70%), bound to hemoglobin as carbaminohemoglobin (~23%), and dissolved in plasma (~7%)",
    [
        "As bicarbonate ions (~70%), bound to albumin (~23%), and as carbonic acid crystals (~7%)",
        "Bound to hemoglobin (~98%) and dissolved in plasma (~2%)",
        "Dissolved in plasma (~70%), as bicarbonate (~23%), and bound to hemoglobin (~7%)",
    ],
    "The largest share is converted by carbonic anhydrase into an ion that also buffers the blood.",
    "CO₂ travels mostly as **bicarbonate (HCO₃⁻, ~70%)** after carbonic anhydrase converts CO₂ "
    "and water to carbonic acid, which dissociates. About 23% binds the globin portion of "
    "hemoglobin (**carbaminohemoglobin**) and ~7% dissolves directly in plasma.",
)

Q(
    TOPIC_RESP,
    "What is the normal adult respiratory rate?",
    "About 12–20 breaths per minute",
    ["About 4–8 breaths per minute", "About 30–40 breaths per minute", "About 60–100 breaths per minute"],
    "It is far slower than the resting heart rate.",
    "A normal resting adult breathes about **12–20 times per minute** (eupnea). Newborns are "
    "much faster (30–60/min).",
)

Q(
    TOPIC_RESP,
    "What is the most important chemical regulator of respiration?",
    "Carbon dioxide levels in the blood (detected largely through changes in H⁺/pH)",
    [
        "Oxygen levels in the blood",
        "Blood glucose concentration",
        "Sodium concentration in the plasma",
    ],
    "The stimulus to breathe comes from the waste gas, not the one you need.",
    "**CO₂** is the primary chemical driver. Rising CO₂ forms carbonic acid, lowering pH; central "
    "chemoreceptors in the medulla detect the H⁺ increase and boost ventilation. Low O₂ is only "
    "a backup stimulus, acting through peripheral chemoreceptors when it falls substantially.",
)

Q(
    TOPIC_RESP,
    "Which two muscles produce quiet inhalation, and how does air enter?",
    "The diaphragm and external intercostals contract, enlarging the thoracic cavity so intrapulmonary pressure falls below atmospheric pressure and air flows in",
    [
        "The diaphragm and internal intercostals contract, raising intrapulmonary pressure above atmospheric pressure so air is pulled in",
        "The abdominal muscles and internal intercostals contract, decreasing thoracic volume and drawing air in",
        "The diaphragm relaxes and the rib cage recoils, lowering thoracic volume so air rushes in",
    ],
    "Boyle's law: increase the volume of a container and the pressure inside drops.",
    "The **diaphragm** flattens downward and the **external intercostals** lift the ribs up and "
    "out. Thoracic volume increases, so intrapulmonary pressure drops **below** atmospheric "
    "(~−1 mmHg) and air flows down its pressure gradient into the lungs.",
)

Q(
    TOPIC_RESP,
    "How does normal quiet **exhalation** occur?",
    "It is passive: the inspiratory muscles relax and elastic recoil decreases thoracic volume, raising intrapulmonary pressure above atmospheric pressure",
    [
        "It is active: the internal intercostals and abdominal muscles must contract forcefully",
        "It is passive: the diaphragm contracts further, pushing air out of the lungs",
        "It is active: the diaphragm and external intercostals contract to squeeze the lungs",
    ],
    "Quiet exhalation costs the body essentially no muscular energy.",
    "Quiet exhalation is **passive**. The diaphragm and external intercostals relax, elastic "
    "recoil of the lungs and chest wall shrinks thoracic volume, intrapulmonary pressure rises "
    "**above** atmospheric (~+1 mmHg), and air flows out. Forced exhalation is the one that "
    "recruits internal intercostals and abdominal muscles.",
)

Q(
    TOPIC_RESP,
    "Where is the respiratory center located in the brain?",
    "In the medulla oblongata, with modification from the pons — both in the brainstem",
    ["In the cerebral cortex", "In the cerebellum", "In the hypothalamus"],
    "It has to be somewhere that keeps working while you sleep.",
    "The **medulla oblongata** houses the rhythm-generating respiratory centers, and the **pons** "
    "smooths the transition between inhalation and exhalation. Both are brainstem structures, "
    "which is why breathing continues without conscious thought.",
)

Q(
    TOPIC_RESP,
    "Which term means **difficult or labored breathing**?",
    "Dyspnea",
    ["Apnea", "Eupnea", "Hyperpnea"],
    "The prefix 'dys-' means difficult or painful throughout medical terminology.",
    "**Dyspnea** = labored breathing. **Apnea** = absence of breathing. **Eupnea** = normal quiet "
    "breathing. **Hyperpnea** = increased depth/rate of breathing, as during exercise.",
)

Q(
    TOPIC_RESP,
    "Which term means the **temporary cessation of breathing**?",
    "Apnea",
    ["Dyspnea", "Eupnea", "Hyperpnea"],
    "The prefix 'a-' means without.",
    "**Apnea** is the absence of breathing (as in sleep apnea). Eupnea is normal breathing, "
    "dyspnea is difficult breathing, and hyperpnea is increased breathing depth and rate.",
)

Q(
    TOPIC_RESP,
    "What is the function of the **epiglottis**?",
    "It folds down over the glottis during swallowing to keep food and liquid out of the larynx",
    [
        "It vibrates to produce sound during speech",
        "It warms and humidifies incoming air",
        "It forms the rigid anterior wall of the trachea",
    ],
    "It matters most while swallowing, not while breathing.",
    "The **epiglottis** is an elastic cartilage flap that covers the **glottis** (the vocal-cord "
    "opening) during deglutition, routing food into the esophagus. When it fails, material enters "
    "the airway and you choke or aspirate.",
)

Q(
    TOPIC_RESP,
    "What is the function of the **nasal conchae**?",
    "They create turbulence that warms, humidifies, and filters incoming air",
    [
        "They house the vocal cords",
        "They connect the middle ear to the nasopharynx",
        "They secrete surfactant into the nasal cavity",
    ],
    "Their shelf-like shape forces air to swirl rather than flow straight through.",
    "The **conchae (turbinates)** increase mucosal surface area and swirl incoming air so it "
    "contacts warm, moist, mucus-covered epithelium — conditioning the air and trapping particles "
    "before they reach the lungs.",
)

Q(
    TOPIC_RESP,
    "Which region of the pharynx contains the openings of the **auditory (Eustachian) tubes**?",
    "The nasopharynx",
    ["The oropharynx", "The laryngopharynx", "The glottis"],
    "The auditory tubes equalize middle-ear pressure and open at the level of the nasal cavity.",
    "The **nasopharynx** sits behind the nasal cavity and receives the auditory tubes, which "
    "equalize pressure across the tympanic membrane. The oropharynx and laryngopharynx carry both "
    "air and food.",
)

Q(
    TOPIC_RESP,
    "Which laryngeal structures produce sound as air passes between them?",
    "The true vocal cords (vocal folds)",
    [
        "The false vocal cords (vestibular folds)",
        "The cricoid cartilage",
        "The nasal conchae",
    ],
    "Only one pair of folds actually vibrates; the other pair protects the airway.",
    "The **true vocal cords** vibrate as air passes through the glottis, producing sound; tension "
    "and length determine pitch. The vestibular (false) folds do not produce sound — they help "
    "close the airway.",
)

Q(
    TOPIC_RESP,
    "Which structure contains the **olfactory epithelium**?",
    "The roof of the nasal cavity",
    ["The laryngopharynx", "The trachea", "The alveolar ducts"],
    "Odor molecules must reach it in inhaled air, high up in the nose.",
    "The **olfactory epithelium** lines the superior nasal cavity, where receptor neurons detect "
    "odorants and send signals through the cribriform plate to the olfactory bulb.",
)


# ===========================================================================
# Module 5 — Digestive System (Ch. 23)
# ===========================================================================

Q(
    TOPIC_DIG,
    "Which list correctly gives the major functions of the digestive system?",
    "Ingestion, secretion, mixing and propulsion, digestion, absorption, and defecation",
    [
        "Ingestion, filtration, reabsorption, secretion, and excretion",
        "Ventilation, gas exchange, and transport of gases",
        "Ingestion, circulation, respiration, and hormone production",
    ],
    "One of the wrong answers describes the kidney and one describes the lungs.",
    "The digestive system **ingests** food, **secretes** fluids and enzymes, **mixes and propels** "
    "material, **digests** it mechanically and chemically, **absorbs** nutrients, and eliminates "
    "waste by **defecation**. Filtration/reabsorption/secretion/excretion describes urine formation.",
)

Q(
    TOPIC_DIG,
    "Which set lists **accessory organs** of the digestive system (not organs of the GI tract itself)?",
    "Teeth, tongue, salivary glands, liver, gallbladder, and pancreas",
    [
        "Mouth, pharynx, esophagus, stomach, small intestine, and large intestine",
        "Stomach, liver, small intestine, and pancreas",
        "Esophagus, gallbladder, colon, and rectum",
    ],
    "The GI tract is the continuous tube food actually travels through; accessory organs sit outside it and contribute secretions.",
    "The **GI tract** is mouth → pharynx → esophagus → stomach → small intestine → large intestine "
    "→ anus. The **accessory organs** — teeth, tongue, salivary glands, liver, gallbladder, "
    "pancreas — are never in the path of food; they empty secretions into the tube.",
)

Q(
    TOPIC_DIG,
    "What are the four layers (tunics) of the alimentary canal, from the lumen outward?",
    "Mucosa, submucosa, muscularis (externa), serosa/adventitia",
    [
        "Serosa, muscularis, submucosa, mucosa",
        "Endothelium, media, adventitia, serosa",
        "Mucosa, muscularis, submucosa, serosa",
    ],
    "Start at the surface touching the food and work outward.",
    "From the lumen out: **mucosa** (epithelium + lamina propria + muscularis mucosae), "
    "**submucosa** (connective tissue, vessels, submucosal plexus), **muscularis externa** "
    "(circular + longitudinal smooth muscle, myenteric plexus), and **serosa** (or adventitia "
    "where the organ is retroperitoneal).",
)

Q(
    TOPIC_DIG,
    "What is the difference between mechanical and chemical digestion?",
    "Mechanical digestion physically breaks food into smaller pieces; chemical digestion uses enzymes to break chemical bonds into absorbable molecules",
    [
        "Mechanical digestion occurs only in the mouth; chemical digestion occurs only in the stomach",
        "Mechanical digestion uses enzymes; chemical digestion uses muscular churning",
        "Mechanical digestion absorbs nutrients; chemical digestion eliminates waste",
    ],
    "One changes the *size* of food, the other changes its *molecular structure*.",
    "**Mechanical**: chewing, churning in the stomach, segmentation in the small intestine — "
    "increases surface area without changing chemistry. **Chemical**: enzymes such as amylase, "
    "pepsin and lipase hydrolyze macromolecules into monomers the body can absorb.",
)

Q(
    TOPIC_DIG,
    "Define **peristalsis**.",
    "Waves of alternating smooth muscle contraction and relaxation that propel material along the GI tract",
    [
        "Back-and-forth mixing contractions that do not move material forward",
        "The involuntary closing of a sphincter to prevent reflux",
        "Enzymatic breakdown of nutrients into absorbable units",
    ],
    "The word describes forward movement, not mixing.",
    "**Peristalsis** is the propulsive wave — circular muscle contracts behind the bolus and "
    "relaxes ahead of it. (The mixing-in-place motion of the small intestine is **segmentation**.)",
)

Q(
    TOPIC_DIG,
    "What are the functions of the myenteric and submucosal plexuses?",
    "The myenteric plexus controls GI motility; the submucosal plexus controls secretion and local blood flow",
    [
        "The myenteric plexus controls secretion; the submucosal plexus controls motility",
        "Both plexuses control only the release of bile from the gallbladder",
        "The myenteric plexus absorbs nutrients; the submucosal plexus stores them",
    ],
    "Their names tell you where they sit — and each controls what surrounds it.",
    "The **myenteric plexus** lies between the muscle layers of the muscularis externa and drives "
    "**motility**. The **submucosal plexus** lies in the submucosa near the glands and controls "
    "**secretion** and local blood flow. Together they form the enteric nervous system.",
)

Q(
    TOPIC_DIG,
    "What is the serous membrane covering the abdominal organs called, and what are its two layers?",
    "The peritoneum — visceral peritoneum on the organs and parietal peritoneum lining the abdominal wall",
    [
        "The pleura — visceral and parietal layers",
        "The pericardium — visceral and parietal layers",
        "The mesentery — superficial and deep layers",
    ],
    "Same visceral/parietal naming pattern as the lungs and heart, different cavity.",
    "The **peritoneum** is the largest serous membrane. **Visceral peritoneum** covers the "
    "organs, **parietal peritoneum** lines the cavity wall, and serous fluid between them "
    "reduces friction as organs move.",
)

Q(
    TOPIC_DIG,
    "What does **retroperitoneal** mean, and which organ is an example?",
    "Lying posterior to the parietal peritoneum rather than being suspended within the cavity — for example, the kidneys, pancreas, or duodenum",
    [
        "Lying completely surrounded by visceral peritoneum — for example, the stomach",
        "Lying within the thoracic cavity — for example, the esophagus",
        "Lying inside the pelvic cavity — for example, the urinary bladder only",
    ],
    "'Retro-' means behind — behind the peritoneal membrane.",
    "**Retroperitoneal** organs sit behind the parietal peritoneum and are covered on their "
    "anterior surface only: the **kidneys, adrenal glands, pancreas, most of the duodenum, and "
    "the ascending and descending colon**.",
)

Q(
    TOPIC_DIG,
    "Define **mastication** and **deglutition**.",
    "Mastication is chewing; deglutition is swallowing",
    [
        "Mastication is swallowing; deglutition is chewing",
        "Mastication is enzymatic digestion; deglutition is absorption",
        "Mastication is stomach churning; deglutition is vomiting",
    ],
    "Mastication happens first, in the mouth.",
    "**Mastication** (chewing) mechanically breaks food and mixes it with saliva to form a bolus. "
    "**Deglutition** (swallowing) moves that bolus from mouth to stomach in voluntary, "
    "pharyngeal, and esophageal phases.",
)

Q(
    TOPIC_DIG,
    "What are the three major pairs of salivary glands?",
    "Parotid, submandibular, and sublingual",
    [
        "Parotid, thyroid, and sublingual",
        "Submandibular, sublingual, and pancreatic",
        "Parotid, gastric, and duodenal",
    ],
    "Their names describe their locations: near the ear, under the jaw, and under the tongue.",
    "The **parotid** (anterior to the ear), **submandibular** (below the mandible), and "
    "**sublingual** (beneath the tongue) glands produce saliva containing salivary amylase, "
    "lingual lipase, mucus and lysozyme.",
)

Q(
    TOPIC_DIG,
    "What is the primary function of the esophagus?",
    "To transport the bolus from the pharynx to the stomach by peristalsis; it performs no absorption",
    [
        "To begin the chemical digestion of proteins with pepsin",
        "To absorb water and electrolytes from the bolus",
        "To store food until the stomach is ready to receive it",
    ],
    "It is a muscular tube, not a digestive or absorptive organ.",
    "The **esophagus** is a collapsible muscular tube that moves food by peristalsis through the "
    "**lower esophageal (cardiac) sphincter** into the stomach. Its mucus lubricates the bolus; "
    "it does not digest or absorb.",
)

Q(
    TOPIC_DIG,
    "Which stomach region is the dome-shaped superior portion that sits under the diaphragm?",
    "The fundus",
    ["The cardia", "The pylorus", "The body"],
    "Picture the stomach's silhouette — this part balloons up above the entrance.",
    "The **fundus** is the dome above and left of the cardia. The **cardia** surrounds the "
    "esophageal opening, the **body** is the large central region, and the **pylorus** funnels "
    "chyme through the pyloric sphincter into the duodenum.",
)

Q(
    TOPIC_DIG,
    "What are **rugae** in the stomach?",
    "Folds of the gastric mucosa that flatten out to allow the stomach to expand",
    [
        "Circular folds of the small intestine that slow the movement of chyme",
        "Pouches of the large intestine created by the teniae coli",
        "Finger-like projections that absorb nutrients",
    ],
    "They disappear when the stomach fills.",
    "**Rugae** are temporary folds of the gastric mucosa and submucosa that unfold as the stomach "
    "distends. (Circular folds = plicae circulares in the small intestine; pouches = haustra in "
    "the large intestine.)",
)

Q(
    TOPIC_DIG,
    "What are the three main components of gastric juice and their functions?",
    "Hydrochloric acid (denatures protein, activates pepsinogen, kills microbes), pepsinogen/pepsin (digests protein), and mucus (protects the stomach lining)",
    [
        "Bile (emulsifies fat), amylase (digests starch), and bicarbonate (neutralizes acid)",
        "Hydrochloric acid, insulin, and glucagon",
        "Trypsin, lipase, and nucleases",
    ],
    "One of the distractors lists pancreatic secretions instead of gastric ones.",
    "Gastric juice contains **HCl** (pH ~2; denatures proteins, converts pepsinogen to pepsin, "
    "kills pathogens), **pepsinogen → pepsin** (protein digestion), and **mucus** (the alkaline "
    "barrier protecting the epithelium). Intrinsic factor is also secreted.",
)

Q(
    TOPIC_DIG,
    "What do **parietal cells** of the stomach secrete?",
    "Hydrochloric acid and intrinsic factor",
    ["Pepsinogen and gastric lipase", "Mucus and bicarbonate", "Gastrin and histamine"],
    "These cells produce both an acid and the one gastric product you cannot live without.",
    "**Parietal cells** secrete **HCl** and **intrinsic factor**. Intrinsic factor is required "
    "for **vitamin B₁₂ absorption in the ileum**; without it, B₁₂ deficiency causes pernicious "
    "anemia — which is why intrinsic factor is the only indispensable stomach secretion.",
)

Q(
    TOPIC_DIG,
    "What is the function of **chief cells** in the stomach?",
    "They secrete pepsinogen, the inactive precursor of the protein-digesting enzyme pepsin",
    [
        "They secrete hydrochloric acid",
        "They secrete intrinsic factor for vitamin B₁₂ absorption",
        "They secrete the alkaline mucus that lines the stomach",
    ],
    "They make an enzyme precursor — released inactive so it can't digest the cell that made it.",
    "**Chief cells** secrete **pepsinogen** (activated to **pepsin** by HCl) and gastric lipase. "
    "Secreting the enzyme in inactive form protects the chief cells themselves.",
)

Q(
    TOPIC_DIG,
    "Define **chyme**.",
    "The semi-fluid, acidic mixture of partially digested food and gastric juice that leaves the stomach",
    [
        "The bolus of chewed food mixed with saliva in the mouth",
        "The alkaline fluid secreted by the pancreas",
        "The waste material stored in the rectum before defecation",
    ],
    "It is what the stomach produces, not what it receives.",
    "**Chyme** is the creamy, acidic paste of food plus gastric juice released in small squirts "
    "through the pyloric sphincter into the duodenum. A chewed mouthful before swallowing is a **bolus**.",
)

Q(
    TOPIC_DIG,
    "Why is the **mucosal barrier** of the stomach important?",
    "Its thick alkaline mucus and tight junctions prevent the stomach's own acid and pepsin from digesting the stomach wall",
    [
        "It absorbs the majority of nutrients from chyme",
        "It secretes the enzymes that digest carbohydrates",
        "It regulates the rate at which bile enters the duodenum",
    ],
    "The stomach's contents are as acidic as battery acid — something has to stand between them and living tissue.",
    "The **mucosal barrier** is a bicarbonate-rich mucus layer, epithelial cells joined by tight "
    "junctions, and rapid cell replacement (every 3–6 days). When it fails, acid and pepsin "
    "erode the wall, producing **peptic ulcers**.",
)

Q(
    TOPIC_DIG,
    "What are the three regions of the small intestine, in order?",
    "Duodenum, jejunum, ileum",
    ["Duodenum, ileum, jejunum", "Jejunum, duodenum, ileum", "Cecum, jejunum, ileum"],
    "The first segment receives chyme from the stomach; the last one meets the large intestine.",
    "Chyme passes through the **duodenum** (~25 cm; receives bile and pancreatic juice), the "
    "**jejunum** (most absorption), and the **ileum** (B₁₂ and bile salt absorption), then "
    "through the ileocecal valve into the large intestine.",
)

Q(
    TOPIC_DIG,
    "Which two sphincters bound the small intestine at its beginning and end?",
    "The pyloric sphincter (from the stomach) and the ileocecal valve/sphincter (to the large intestine)",
    [
        "The lower esophageal sphincter and the pyloric sphincter",
        "The ileocecal valve and the internal anal sphincter",
        "The hepatopancreatic sphincter and the external anal sphincter",
    ],
    "Name the doorway in from the stomach and the doorway out to the colon.",
    "The **pyloric sphincter** meters chyme from the stomach into the duodenum; the **ileocecal "
    "valve** controls flow from the ileum into the cecum and prevents backflow of bacteria-rich "
    "colon contents.",
)

Q(
    TOPIC_DIG,
    "How do plicae circulares, villi, and microvilli contribute to small intestine function?",
    "They dramatically increase surface area for digestion and absorption, and the circular folds also slow and swirl the chyme",
    [
        "They secrete the enzymes that digest all fats",
        "They generate the peristaltic waves that propel chyme",
        "They absorb water and compact waste into feces",
    ],
    "Three levels of folding, all serving the same purpose.",
    "**Plicae circulares** (permanent circular folds) force chyme to spiral and slow its passage; "
    "**villi** are finger-like mucosal projections containing capillaries and a lacteal; "
    "**microvilli** form the brush border that also carries digestive enzymes. Together they "
    "raise the absorptive surface enormously.",
)

Q(
    TOPIC_DIG,
    "Where are **Peyer's patches** located and what do they do?",
    "In the wall of the ileum, where their lymphoid tissue guards against bacteria entering from the intestinal lumen",
    [
        "In the duodenum, where they secrete bicarbonate to neutralize acid",
        "In the stomach wall, where they secrete intrinsic factor",
        "In the large intestine, where they synthesize vitamin K",
    ],
    "They are intestinal MALT, and they concentrate where the bacterial load is highest before the colon.",
    "**Peyer's patches** are aggregated lymphoid nodules (MALT) in the **ileum**. They sit where "
    "the bacterial population climbs sharply, and they mount immune responses to microbes that "
    "would otherwise cross the intestinal wall.",
)

Q(
    TOPIC_DIG,
    "What are the main functions of the **large intestine**?",
    "Absorbing water and electrolytes, housing bacteria that synthesize vitamins K and some B vitamins, and forming and eliminating feces",
    [
        "Absorbing the majority of nutrients from chyme",
        "Producing bile and storing glycogen",
        "Secreting most of the body's digestive enzymes",
    ],
    "By this point almost all nutrients are gone — what's left is water and waste.",
    "The **large intestine** absorbs remaining water and electrolytes, hosts flora that produce "
    "**vitamin K and B vitamins**, compacts and stores feces, and eliminates them. It secretes "
    "mucus but essentially no digestive enzymes.",
)

Q(
    TOPIC_DIG,
    "What are the pouches of the large intestine wall called?",
    "Haustra",
    ["Rugae", "Villi", "Plicae circulares"],
    "They are created because the longitudinal muscle bands (teniae coli) are shorter than the colon itself.",
    "**Haustra** are the pocket-like sacs of the colon, formed by tone in the **teniae coli**. "
    "Rugae are gastric folds; villi and plicae circulares belong to the small intestine.",
)

Q(
    TOPIC_DIG,
    "Which sequence correctly traces material through the large intestine?",
    "Cecum → ascending colon → transverse colon → descending colon → sigmoid colon → rectum → anal canal",
    [
        "Cecum → descending colon → transverse colon → ascending colon → sigmoid colon → rectum",
        "Ascending colon → cecum → transverse colon → sigmoid colon → descending colon → rectum",
        "Cecum → transverse colon → ascending colon → descending colon → rectum → sigmoid colon",
    ],
    "Follow it up the right side, across, then down the left.",
    "Material enters the **cecum** (with the attached appendix), travels up the **ascending "
    "colon**, across the **transverse colon**, down the **descending colon**, through the "
    "S-shaped **sigmoid colon** to the **rectum** and **anal canal**.",
)

Q(
    TOPIC_DIG,
    "What role does the liver play in **hepatic portal circulation**?",
    "It receives nutrient-rich blood draining from the GI tract via the hepatic portal vein and processes, stores, and detoxifies those substances before the blood reaches the rest of the body",
    [
        "It pumps oxygenated blood directly from the heart to the intestines",
        "It filters urine before it reaches the kidneys",
        "It sends absorbed nutrients straight to the systemic circulation without processing",
    ],
    "Everything absorbed by the intestines makes one mandatory stop before entering general circulation.",
    "The **hepatic portal vein** delivers blood from the stomach, intestines, spleen and pancreas "
    "to the liver first. The liver stores glucose as glycogen, processes amino acids and lipids, "
    "and detoxifies drugs and toxins — the 'first pass' before the blood reaches the heart.",
)

Q(
    TOPIC_DIG,
    "How does bile contribute to fat digestion, and where is it produced?",
    "Bile is produced by the liver and emulsifies fats — breaking large fat globules into small droplets that greatly increase the surface area available to lipase",
    [
        "Bile is produced by the gallbladder and chemically digests fats into fatty acids and glycerol",
        "Bile is produced by the pancreas and neutralizes stomach acid entering the duodenum",
        "Bile is produced by the liver and enzymatically breaks the peptide bonds in proteins",
    ],
    "Bile contains no enzymes at all — it's a detergent, not a digester.",
    "The **liver** produces bile; the gallbladder only stores and concentrates it. Bile salts "
    "**emulsify** fat, mechanically dispersing globules into droplets so pancreatic lipase has "
    "far more surface to work on. Emulsification is mechanical, not chemical.",
)

Q(
    TOPIC_DIG,
    "What is the function of the **gallbladder**?",
    "To store and concentrate bile, then release it into the duodenum when fatty chyme arrives",
    [
        "To produce bile from the breakdown of red blood cells",
        "To secrete digestive enzymes and bicarbonate into the duodenum",
        "To store glycogen and release glucose between meals",
    ],
    "It is a reservoir, not a factory.",
    "The **gallbladder** stores and concentrates liver-produced bile. When fatty chyme enters the "
    "duodenum, **CCK** triggers gallbladder contraction, sending bile through the cystic and "
    "common bile ducts to the duodenum.",
)

Q(
    TOPIC_DIG,
    "Why is the pancreas considered **both** an endocrine and an exocrine gland?",
    "It secretes hormones such as insulin and glucagon into the blood (endocrine) and digestive enzymes plus bicarbonate into the duodenum through ducts (exocrine)",
    [
        "It secretes bile into ducts and hormones into the blood",
        "It secretes enzymes into the blood and hormones into the duodenum",
        "It stores hormones produced by the liver and releases them into the intestine",
    ],
    "Endocrine = into the blood, no ducts. Exocrine = through a duct onto a surface or into a cavity.",
    "The **islets of Langerhans** release **insulin and glucagon** into the bloodstream "
    "(endocrine). The **acinar cells** release pancreatic juice — amylase, lipase, proteases, "
    "nucleases and bicarbonate — through the pancreatic duct into the duodenum (exocrine).",
)

Q(
    TOPIC_DIG,
    "What are the two types of secretions the pancreas contributes to digestion?",
    "A bicarbonate-rich alkaline fluid that neutralizes acidic chyme, and digestive enzymes that break down all four macromolecule types",
    [
        "Bile salts and intrinsic factor",
        "Hydrochloric acid and pepsinogen",
        "Mucus and vitamin K",
    ],
    "One secretion changes the pH; the other does the chemical work.",
    "Pancreatic juice contains **bicarbonate** (raises duodenal pH so intestinal and pancreatic "
    "enzymes can function and protects the mucosa) and **enzymes**: pancreatic amylase, lipase, "
    "trypsin/chymotrypsin, and nucleases.",
)

Q(
    TOPIC_DIG,
    "What do salivary and pancreatic **amylase** digest?",
    "Starches and other carbohydrates",
    ["Proteins", "Triglycerides", "Nucleic acids"],
    "The '-amyl-' root refers to starch.",
    "**Amylase** breaks starch into smaller sugars (maltose, dextrins). Salivary amylase begins "
    "this in the mouth; pancreatic amylase continues it in the small intestine, where brush-border "
    "enzymes finish the job.",
)

Q(
    TOPIC_DIG,
    "What do lingual, gastric, and pancreatic **lipase** digest?",
    "Triglycerides (fats), into fatty acids and monoglycerides",
    ["Starches into disaccharides", "Proteins into amino acids", "DNA and RNA into nucleotides"],
    "The '-lip-' root means fat.",
    "**Lipases** hydrolyze triglycerides into fatty acids and monoglycerides. Pancreatic lipase "
    "does most of the work in the small intestine, and it works far better on fat that bile "
    "salts have already emulsified.",
)

Q(
    TOPIC_DIG,
    "What does **pepsin** digest, and what activates it?",
    "It digests proteins, and it is activated from pepsinogen by hydrochloric acid in the stomach",
    [
        "It digests starch, and it is activated by bile salts",
        "It digests fats, and it is activated by pancreatic bicarbonate",
        "It digests nucleic acids, and it is activated by intrinsic factor",
    ],
    "It is the stomach's enzyme, and it needs the stomach's very low pH to work.",
    "**Pepsin** is the stomach's protein-digesting enzyme. Chief cells release inactive "
    "**pepsinogen**, which **HCl** converts to active pepsin. It works optimally at pH ~2 and is "
    "inactivated in the alkaline small intestine.",
)

Q(
    TOPIC_DIG,
    "What do **nucleases** digest?",
    "Nucleic acids (DNA and RNA), into nucleotides",
    ["Proteins into peptides", "Starch into maltose", "Fats into fatty acids"],
    "The name tells you the substrate directly.",
    "Pancreatic **nucleases** (deoxyribonuclease and ribonuclease) hydrolyze DNA and RNA into "
    "nucleotides, which brush-border enzymes further reduce to bases, sugars and phosphates for absorption.",
)


# ===========================================================================
# Module 6 — Urinary System and Acid-Base Balance (Ch. 25, 26)
# ===========================================================================

Q(
    TOPIC_URIN,
    "Which list gives the main functions of the urinary system?",
    "Excreting nitrogenous wastes, regulating blood volume and pressure, balancing electrolytes and blood pH, and helping regulate red blood cell production",
    [
        "Digesting proteins, absorbing nutrients, and eliminating solid waste",
        "Exchanging oxygen and carbon dioxide and regulating body temperature",
        "Producing gametes and secreting sex hormones",
    ],
    "The kidney does far more than make urine — think blood pressure, pH, and electrolytes.",
    "The urinary system excretes **urea, creatinine and uric acid**; regulates **blood volume and "
    "pressure** (renin, water balance); maintains **electrolyte and acid-base balance**; secretes "
    "**erythropoietin** for RBC production; and activates **vitamin D**.",
)

Q(
    TOPIC_URIN,
    "What are the organs of the urinary system?",
    "Two kidneys, two ureters, the urinary bladder, and the urethra",
    [
        "Two kidneys, the bladder, the urethra, and the prostate",
        "Two kidneys, two ureters, the bladder, and the rectum",
        "Two ureters, the bladder, the urethra, and the adrenal glands",
    ],
    "Four structure types: the filters, the tubes down, the storage tank, and the exit.",
    "The **kidneys** form urine; the **ureters** carry it to the **bladder**, which stores it; "
    "the **urethra** conducts it out. The adrenal glands sit on the kidneys but belong to the "
    "endocrine system.",
)

Q(
    TOPIC_URIN,
    "What is the functional unit of the kidney called?",
    "The nephron",
    ["The renal pyramid", "The glomerulus", "The renal corpuscle"],
    "About a million of them per kidney do the actual work of urine formation.",
    "The **nephron** is the functional unit — roughly 1 million per kidney. Each has a **renal "
    "corpuscle** (glomerulus + glomerular capsule) and a **renal tubule** (PCT, nephron loop, "
    "DCT) emptying into a collecting duct.",
)

Q(
    TOPIC_URIN,
    "Which part of the nephron is responsible for **filtration**?",
    "The renal corpuscle — the glomerulus and glomerular (Bowman's) capsule",
    ["The proximal convoluted tubule", "The nephron loop (loop of Henle)", "The collecting duct"],
    "Filtration happens where blood is under high pressure inside a capillary ball.",
    "The **renal corpuscle** filters. High hydrostatic pressure in the **glomerulus** — kept high "
    "because the efferent arteriole is narrower than the afferent — pushes water and small solutes "
    "into the **glomerular capsule** as filtrate.",
)

Q(
    TOPIC_URIN,
    "Which part of the nephron performs the **greatest amount of reabsorption**?",
    "The proximal convoluted tubule (PCT)",
    ["The distal convoluted tubule (DCT)", "The glomerular capsule", "The minor calyx"],
    "Its cells are packed with microvilli and mitochondria — a brush border built for bulk transport.",
    "The **PCT** reabsorbs roughly 65% of filtered water and Na⁺ and essentially **100% of "
    "glucose and amino acids** under normal conditions. Its brush border and mitochondria supply "
    "the surface area and ATP for that workload.",
)

Q(
    TOPIC_URIN,
    "Which molecules normally **cannot** be filtered out of the blood into the glomerular filtrate?",
    "Blood cells and large plasma proteins",
    [
        "Water, glucose, and amino acids",
        "Sodium, potassium, and chloride ions",
        "Urea, creatinine, and uric acid",
    ],
    "Anything too large to pass the filtration membrane stays in the blood.",
    "The filtration membrane blocks **formed elements (RBCs, WBCs, platelets) and large proteins "
    "like albumin**. Water, ions, glucose, amino acids and nitrogenous wastes pass freely. Protein "
    "or blood in urine (proteinuria, hematuria) signals damage to that membrane.",
)

Q(
    TOPIC_URIN,
    "What are the two types of nephrons and how do they differ?",
    "Cortical nephrons (~85%) lie mostly in the cortex and handle most filtration; juxtamedullary nephrons have long loops descending deep into the medulla and are essential for producing concentrated urine",
    [
        "Cortical nephrons produce concentrated urine; juxtamedullary nephrons perform all filtration",
        "Cortical nephrons filter proteins; juxtamedullary nephrons filter blood cells",
        "Cortical nephrons secrete renin; juxtamedullary nephrons secrete erythropoietin",
    ],
    "Which one dips deepest into the salty medulla?",
    "**Cortical nephrons** (~85%) have short loops and do the bulk of routine filtration. "
    "**Juxtamedullary nephrons** have long nephron loops and vasa recta that establish the "
    "medullary concentration gradient, allowing the kidney to conserve water by concentrating urine.",
)

Q(
    TOPIC_URIN,
    "What is **renin** and what does the renin-angiotensin system do?",
    "Renin is an enzyme released by the kidney when blood pressure falls; it starts a cascade producing angiotensin II, which constricts vessels and triggers aldosterone, raising blood pressure and blood volume",
    [
        "Renin is a hormone from the adrenal cortex that lowers blood pressure by causing sodium loss",
        "Renin is an enzyme that directly filters sodium out of the blood in the glomerulus",
        "Renin is a hormone from the posterior pituitary that increases water reabsorption",
    ],
    "The kidney releases it when it senses low pressure — so the outcome must be raising pressure.",
    "**Renin** (from juxtaglomerular cells) converts angiotensinogen to angiotensin I, which ACE "
    "converts to **angiotensin II**. Angiotensin II is a potent vasoconstrictor and stimulates "
    "**aldosterone** (Na⁺ and water retention) and **ADH**, plus thirst — all raising blood volume "
    "and blood pressure.",
)

Q(
    TOPIC_URIN,
    "Define **micturition** and describe what triggers it.",
    "Micturition is urination; stretch receptors in the bladder wall fire as it fills (around 200–300 mL), triggering a reflex that contracts the detrusor muscle and relaxes the internal urethral sphincter",
    [
        "Micturition is the filtration of blood in the glomerulus, triggered by high blood pressure",
        "Micturition is the reabsorption of water in the collecting duct, triggered by ADH",
        "Micturition is the transport of urine down the ureters, triggered by peristalsis",
    ],
    "The trigger is mechanical — the bladder wall being stretched.",
    "**Micturition** (voiding) begins when **stretch receptors** signal bladder filling. The "
    "reflex contracts the **detrusor muscle** and relaxes the involuntary **internal urethral "
    "sphincter**; the voluntary **external sphincter** gives conscious control.",
)

Q(
    TOPIC_URIN,
    "Which of the following are **normal** constituents of urine?",
    "Water, urea, creatinine, uric acid, and various ions such as sodium and potassium",
    [
        "Water, glucose, and plasma proteins",
        "Water, red blood cells, and bile pigments",
        "Water, ketones, and white blood cells",
    ],
    "Normal urine contains nitrogenous wastes and ions — nothing the body still wants.",
    "Normal urine is ~95% water plus **urea** (protein metabolism), **creatinine** (muscle "
    "metabolism), **uric acid** (nucleic acid metabolism), and electrolytes. Glucose, protein, "
    "blood, ketones and bile are all abnormal findings.",
)

Q(
    TOPIC_URIN,
    "The presence of which substance in urine most directly suggests uncontrolled **diabetes mellitus**?",
    "Glucose (glucosuria)",
    ["Urea", "Creatinine", "Sodium"],
    "Normally this molecule is reabsorbed completely in the PCT — unless there's too much of it to keep up with.",
    "**Glucose** is normally 100% reabsorbed by the PCT. When blood glucose exceeds the transport "
    "maximum, the carriers saturate and glucose spills into the urine — **glucosuria**, a classic "
    "sign of diabetes mellitus. Urea and creatinine are normal constituents.",
)

Q(
    TOPIC_URIN,
    "What is the function of **ADH (antidiuretic hormone)**, and how does alcohol affect it?",
    "ADH increases water reabsorption in the collecting ducts, concentrating urine; alcohol inhibits ADH release, causing increased urine output and dehydration",
    [
        "ADH increases sodium reabsorption in the DCT; alcohol enhances its release, causing water retention",
        "ADH decreases water reabsorption; alcohol inhibits it, causing water retention",
        "ADH stimulates red blood cell production; alcohol has no effect on it",
    ],
    "'Anti-diuretic' means 'against urine production' — and alcohol is famously a diuretic.",
    "**ADH** (vasopressin, from the posterior pituitary) inserts aquaporins in the collecting "
    "ducts so more water is reabsorbed and urine becomes concentrated. **Alcohol inhibits ADH "
    "secretion**, so water is lost in dilute urine — the mechanism behind alcohol-related dehydration.",
)

Q(
    TOPIC_URIN,
    "What is the function of **aldosterone**?",
    "It increases sodium (and therefore water) reabsorption and increases potassium secretion in the distal tubule and collecting duct, raising blood volume and pressure",
    [
        "It increases potassium reabsorption and sodium secretion, lowering blood pressure",
        "It stimulates the production of red blood cells in the bone marrow",
        "It directly increases the glomerular filtration rate by dilating the efferent arteriole",
    ],
    "Sodium retention pulls water with it — remember 'where sodium goes, water follows'.",
    "**Aldosterone** (adrenal cortex, stimulated by angiotensin II and high K⁺) drives **Na⁺ "
    "reabsorption and K⁺ secretion** in the DCT/collecting duct. Water follows sodium osmotically, "
    "so blood volume and pressure rise. Erythropoietin is the hormone for RBC production.",
)

Q(
    TOPIC_URIN,
    "How does the ureter move urine to the bladder, and where do the ureters enter it?",
    "By peristaltic waves of smooth muscle (assisted by gravity); they enter obliquely at the posterior wall, forming two corners of the trigone",
    [
        "By ciliary action; they enter at the anterior wall of the bladder",
        "By gravity alone; they enter at the neck of the bladder beside the urethra",
        "By capillary pressure; they enter through the urethra",
    ],
    "The ureters are muscular tubes, and their slanted entry acts as a one-way valve.",
    "Ureteral smooth muscle generates **peristaltic waves** every few seconds. The ureters pierce "
    "the bladder wall **obliquely**, so rising bladder pressure compresses their openings and "
    "prevents reflux. With the internal urethral orifice they outline the **trigone**.",
)

Q(
    TOPIC_URIN,
    "Define **electrolyte**.",
    "A substance that dissociates into ions in solution and can therefore conduct an electric current",
    [
        "Any molecule dissolved in the plasma, whether charged or not",
        "A protein that transports ions across the cell membrane",
        "A hormone that regulates fluid balance in the kidney",
    ],
    "The key property is dissociating into charged particles.",
    "**Electrolytes** dissociate into ions (Na⁺, K⁺, Cl⁻, HCO₃⁻, Ca²⁺) and conduct current. They "
    "govern fluid shifts, membrane potentials, muscle contraction and pH buffering. Glucose "
    "dissolves but does not ionize, so it is a nonelectrolyte.",
)

Q(
    TOPIC_URIN,
    "Approximately what percentage of an average adult's body mass is water?",
    "About 50–60%",
    ["About 20–30%", "About 75–85%", "About 90–95%"],
    "It is a bit more than half, and it declines with age and with higher body fat.",
    "Water is roughly **60%** of body mass in adult males and ~50–55% in adult females (adipose "
    "tissue holds less water). Infants are higher, around 75%.",
)

Q(
    TOPIC_URIN,
    "What is the difference between **intracellular** and **extracellular** fluid?",
    "Intracellular fluid is inside the cells; extracellular fluid is everything outside them, including interstitial fluid and blood plasma",
    [
        "Intracellular fluid is the blood plasma; extracellular fluid is the fluid inside cells",
        "Intracellular fluid is found only in muscle cells; extracellular fluid is found only in blood",
        "Intracellular fluid contains mostly sodium; extracellular fluid contains mostly potassium",
    ],
    "The prefixes tell you the location — and the dominant cation differs in each compartment.",
    "**ICF** is the fluid within cells (~2/3 of body water; K⁺ is its major cation). **ECF** is "
    "outside cells (~1/3) and includes interstitial fluid and plasma, with **Na⁺** as its major cation.",
)

Q(
    TOPIC_URIN,
    "In which compartment is most of the body's water found?",
    "The intracellular compartment (about two-thirds of total body water)",
    [
        "The blood plasma",
        "The interstitial space between cells",
        "The lymphatic vessels",
    ],
    "There are far more liters inside the cells than in all the vessels combined.",
    "About **two-thirds** of body water is **intracellular**. The remaining third is extracellular, "
    "and most of that is interstitial fluid — plasma is only about 20% of the ECF.",
)

Q(
    TOPIC_URIN,
    "What is the primary role of **sodium** in the body?",
    "It is the major cation of extracellular fluid, controlling ECF volume, water distribution, and contributing to nerve and muscle membrane potentials",
    [
        "It is the major cation of intracellular fluid, setting the resting membrane potential",
        "It is the body's principal buffer against changes in blood pH",
        "It is required for blood clotting and bone mineralization",
    ],
    "Where sodium goes, water follows.",
    "**Na⁺** is the dominant **extracellular** cation. Because water follows it osmotically, "
    "sodium balance largely determines ECF volume and thus blood pressure. It also drives "
    "depolarization in nerve and muscle. (K⁺ is the intracellular cation; HCO₃⁻ is the buffer; "
    "Ca²⁺ handles clotting and bone.)",
)

Q(
    TOPIC_URIN,
    "What is the primary role of **potassium** in the body?",
    "It is the major cation of intracellular fluid and is essential for the resting membrane potential of nerve and muscle, including cardiac muscle",
    [
        "It is the major extracellular cation controlling blood volume",
        "It is the main buffer of the blood",
        "It is stored in bone and required for clotting",
    ],
    "Imbalances of this ion are dangerous because of what they do to the heart.",
    "**K⁺** is the chief **intracellular** cation and sets the resting membrane potential. Both "
    "hyperkalemia and hypokalemia disturb cardiac conduction and can cause arrhythmias — which is "
    "why potassium is monitored so closely clinically.",
)

Q(
    TOPIC_URIN,
    "What is the primary role of **bicarbonate (HCO₃⁻)** in the body?",
    "It is the main buffer of the extracellular fluid, binding excess hydrogen ions to resist changes in blood pH",
    [
        "It is the major intracellular cation",
        "It carries oxygen from the lungs to the tissues",
        "It is required for muscle contraction and blood clotting",
    ],
    "It is the base half of the body's most important buffer pair.",
    "**Bicarbonate** is the base in the carbonic acid–bicarbonate buffer system (CO₂ + H₂O ⇌ "
    "H₂CO₃ ⇌ H⁺ + HCO₃⁻). It mops up excess H⁺, and the kidneys regulate how much is retained or "
    "generated — the slow but powerful arm of pH control.",
)

Q(
    TOPIC_URIN,
    "What is the primary role of **calcium** in the body?",
    "Bone and tooth structure, plus muscle contraction, neurotransmitter release, and blood clotting",
    [
        "It is the major cation of extracellular fluid controlling water balance",
        "It is the main buffer of the blood",
        "It carries carbon dioxide from the tissues to the lungs",
    ],
    "Most of it is stored in the skeleton, but the small circulating fraction does critical signaling work.",
    "About 99% of body **calcium** is in bone. The ionized fraction in the ECF is required for "
    "muscle contraction, neurotransmitter release, and the clotting cascade. Levels are controlled "
    "by parathyroid hormone, calcitonin and vitamin D.",
)

Q(
    TOPIC_URIN,
    "Which vitamin is required for the absorption of calcium?",
    "Vitamin D",
    ["Vitamin K", "Vitamin C", "Vitamin B₁₂"],
    "It is the vitamin the skin makes from sunlight and the kidney activates.",
    "**Vitamin D** (activated to calcitriol by the liver and kidney) is required for calcium "
    "absorption in the small intestine. Vitamin K is for clotting factors; B₁₂ needs intrinsic factor.",
)

Q(
    TOPIC_URIN,
    "What is the normal pH range of arterial blood?",
    "7.35 – 7.45",
    ["6.8 – 7.0", "7.0 – 7.2", "7.6 – 7.8"],
    "Slightly alkaline, in a remarkably narrow window.",
    "Normal arterial blood pH is **7.35–7.45**. Below 7.35 is **acidosis**; above 7.45 is "
    "**alkalosis**. Values outside roughly 6.8–8.0 are incompatible with life.",
)

Q(
    TOPIC_URIN,
    "Define **acidosis** and give an example blood pH value.",
    "Arterial blood pH below 7.35 — for example, a pH of 7.20",
    [
        "Arterial blood pH above 7.45 — for example, a pH of 7.60",
        "Arterial blood pH of exactly 7.40 — the normal midpoint",
        "Arterial blood pH below 7.35 — for example, a pH of 7.50",
    ],
    "Acid means more H⁺, which means a *lower* number on the pH scale.",
    "**Acidosis** is blood pH **below 7.35** (e.g., 7.20). More H⁺ in solution means a lower pH. "
    "It depresses the central nervous system, and severe cases lead to coma.",
)

Q(
    TOPIC_URIN,
    "Define **alkalosis** and give an example blood pH value.",
    "Arterial blood pH above 7.45 — for example, a pH of 7.60",
    [
        "Arterial blood pH below 7.35 — for example, a pH of 7.20",
        "Arterial blood pH above 7.45 — for example, a pH of 7.30",
        "Arterial blood pH of exactly 7.40 — the normal midpoint",
    ],
    "Fewer H⁺ ions means a higher number on the pH scale.",
    "**Alkalosis** is blood pH **above 7.45** (e.g., 7.60). It over-excites the nervous system, "
    "causing muscle tetany, numbness and convulsions. Hyperventilation is a common cause.",
)

Q(
    TOPIC_URIN,
    "What causes **metabolic acidosis**?",
    "Non-respiratory causes such as severe diarrhea (bicarbonate loss), kidney failure, ketoacidosis, or excess lactic acid production",
    [
        "Hypoventilation causing carbon dioxide retention",
        "Hyperventilation causing excessive carbon dioxide loss",
        "Prolonged vomiting causing loss of stomach acid",
    ],
    "'Metabolic' means the problem is *not* with CO₂ and the lungs.",
    "**Metabolic acidosis** comes from bicarbonate loss or acid gain outside the respiratory "
    "system: severe **diarrhea**, **renal failure**, **ketoacidosis**, or **lactic acidosis**. "
    "CO₂ retention from hypoventilation is *respiratory* acidosis; prolonged vomiting causes "
    "metabolic *alkalosis*.",
)

Q(
    TOPIC_URIN,
    "What causes **ketoacidosis**?",
    "Breaking down fats for fuel instead of glucose — as in uncontrolled diabetes mellitus or starvation — which produces acidic ketone bodies",
    [
        "Retention of carbon dioxide during hypoventilation",
        "Excessive loss of hydrochloric acid through vomiting",
        "Loss of bicarbonate through severe diarrhea",
    ],
    "It happens when cells cannot use glucose and must burn fat instead.",
    "In **uncontrolled diabetes mellitus** (or starvation), cells cannot take up glucose, so fats "
    "are metabolized for energy. That releases acidic **ketone bodies** (acetoacetic acid, "
    "beta-hydroxybutyric acid), driving blood pH down — a form of metabolic acidosis.",
)

Q(
    TOPIC_URIN,
    "What causes **respiratory acidosis**?",
    "Hypoventilation, which retains carbon dioxide and increases carbonic acid in the blood — as in COPD, emphysema, or airway obstruction",
    [
        "Hyperventilation, which blows off too much carbon dioxide",
        "Severe diarrhea, which causes bicarbonate loss",
        "Excess ketone body production during uncontrolled diabetes",
    ],
    "If CO₂ accumulates, so does carbonic acid.",
    "**Respiratory acidosis** results from **hypoventilation** — COPD, emphysema, airway "
    "obstruction, depression of the respiratory center. Retained CO₂ becomes carbonic acid, "
    "releasing H⁺ and lowering pH. Hyperventilation causes the opposite: respiratory alkalosis.",
)


# ===========================================================================
# Module 7 — Reproductive System (Ch. 27)
# ===========================================================================

Q(
    TOPIC_REPRO,
    "What are the functions of the reproductive system?",
    "Producing gametes, secreting sex hormones, and (in the female) supporting fertilization, pregnancy and childbirth",
    [
        "Filtering blood, balancing electrolytes, and excreting nitrogenous waste",
        "Digesting nutrients and absorbing them into the bloodstream",
        "Exchanging oxygen and carbon dioxide with the environment",
    ],
    "Gametes and hormones are the two universal answers.",
    "The reproductive system **produces gametes** (sperm, oocytes), **secretes sex hormones** "
    "(testosterone, estrogens, progesterone) that drive secondary sex characteristics, and in "
    "females **supports fertilization, implantation, gestation and birth**.",
)

Q(
    TOPIC_REPRO,
    "What are the gonads and gametes of the male and female reproductive systems?",
    "Male: testes producing sperm. Female: ovaries producing oocytes (ova)",
    [
        "Male: prostate producing sperm. Female: uterus producing ova",
        "Male: testes producing testosterone only. Female: ovaries producing estrogen only",
        "Male: epididymis producing sperm. Female: fallopian tubes producing ova",
    ],
    "The gonad is the organ that makes the gamete — and also the sex hormones.",
    "**Gonads** are the **testes** (male) and **ovaries** (female). They produce the **gametes** — "
    "sperm and oocytes — and secrete sex hormones. The prostate and epididymis are accessory "
    "structures, not gonads.",
)

Q(
    TOPIC_REPRO,
    "How do the final products of spermatogenesis and oogenesis differ?",
    "Spermatogenesis yields four functional sperm from one precursor cell; oogenesis yields one functional ovum plus polar bodies that degenerate",
    [
        "Both yield four functional gametes from each precursor cell",
        "Spermatogenesis yields one sperm and three polar bodies; oogenesis yields four ova",
        "Both yield one functional gamete plus three polar bodies",
    ],
    "The egg keeps nearly all the cytoplasm for the future embryo — so the division is deliberately unequal.",
    "**Spermatogenesis** (in the seminiferous tubules) produces **four** haploid sperm per "
    "primary spermatocyte. **Oogenesis** (in the ovaries) divides the cytoplasm unequally, "
    "producing **one** viable ovum with the nutrient stores an embryo needs, plus polar bodies "
    "that degenerate.",
)

Q(
    TOPIC_REPRO,
    "What is the role of **FSH** in males and females?",
    "In males it stimulates sperm production in the seminiferous tubules (via sustentacular cells); in females it stimulates growth and maturation of ovarian follicles",
    [
        "In males it stimulates testosterone secretion by interstitial cells; in females it triggers ovulation",
        "In males it triggers ejaculation; in females it maintains the corpus luteum",
        "In males it produces secondary sex characteristics; in females it thickens the endometrium",
    ],
    "The name says it: Follicle Stimulating Hormone.",
    "**FSH** (anterior pituitary) stimulates **spermatogenesis** in males, acting on sustentacular "
    "(Sertoli) cells, and **follicle development** in females. LH is the one that stimulates "
    "testosterone in males and triggers ovulation in females.",
)

Q(
    TOPIC_REPRO,
    "What is the role of **LH** in males and females?",
    "In males it stimulates the interstitial (Leydig) cells to secrete testosterone; in females a surge of it triggers ovulation and forms the corpus luteum",
    [
        "In males it stimulates sperm production directly; in females it stimulates follicle growth",
        "In males it maintains secondary sex characteristics; in females it maintains pregnancy",
        "In males it stimulates prostate secretion; in females it thins the endometrium",
    ],
    "In females it causes a mid-cycle surge — what event does that surge cause?",
    "**LH** stimulates **testosterone** secretion by interstitial (Leydig) cells in males. In "
    "females the **LH surge** triggers **ovulation** and converts the ruptured follicle into the "
    "**corpus luteum**.",
)

Q(
    TOPIC_REPRO,
    "What are the main functions of **estrogens**?",
    "Developing and maintaining female secondary sex characteristics and reproductive structures, and stimulating the proliferative phase (rebuilding of the endometrium)",
    [
        "Maintaining the secretory phase of the uterine cycle and preparing the breasts for lactation",
        "Stimulating sperm production and male secondary sex characteristics",
        "Triggering ovulation by surging in mid-cycle",
    ],
    "Estrogen dominates the *first* half of the cycle — the rebuilding half.",
    "**Estrogens** (mainly from developing follicles) drive female secondary sex characteristics, "
    "maintain the reproductive organs, and rebuild the endometrium during the **proliferative "
    "phase**. Progesterone runs the secretory phase; LH triggers ovulation.",
)

Q(
    TOPIC_REPRO,
    "What is the main function of **progesterone**?",
    "It maintains and prepares the endometrium for implantation during the secretory phase and helps sustain pregnancy",
    [
        "It rebuilds the endometrium after menstruation during the proliferative phase",
        "It triggers ovulation at mid-cycle",
        "It stimulates the maturation of ovarian follicles",
    ],
    "Its name hints at it: 'pro-gestation'.",
    "**Progesterone**, secreted mainly by the **corpus luteum**, converts the endometrium into a "
    "nutrient-secreting tissue ready to receive an embryo (**secretory phase**) and maintains it "
    "in early pregnancy. When progesterone falls, menstruation follows.",
)

Q(
    TOPIC_REPRO,
    "What are the main functions of **testosterone**?",
    "Stimulating spermatogenesis and developing and maintaining male secondary sex characteristics and reproductive organs",
    [
        "Stimulating follicle growth and the proliferative phase of the uterine cycle",
        "Triggering ovulation and forming the corpus luteum",
        "Maintaining the endometrium during pregnancy",
    ],
    "It is produced by the interstitial cells of the testes under LH stimulation.",
    "**Testosterone** (interstitial/Leydig cells, stimulated by LH) supports **spermatogenesis**, "
    "the growth of the male reproductive organs, and secondary sex characteristics — deepened "
    "voice, body hair, increased muscle and bone mass, and libido.",
)

Q(
    TOPIC_REPRO,
    "What is the function of the **fimbriae**?",
    "Finger-like projections at the end of the fallopian tube that sweep the ovulated oocyte from the ovary into the tube",
    [
        "Muscular bands that expel the fetus during childbirth",
        "Glands that lubricate the vaginal opening",
        "The layer of the uterus shed during menstruation",
    ],
    "They sit at the ovary end of the oviduct and are in motion at ovulation.",
    "The **fimbriae** are ciliated fringes of the infundibulum of the uterine (fallopian) tube. "
    "At ovulation their currents draw the oocyte — which is released into the peritoneal cavity, "
    "not directly into the tube — inside.",
)

Q(
    TOPIC_REPRO,
    "Which structure is the narrow inferior portion of the uterus that opens into the vagina?",
    "The cervix",
    ["The fundus", "The body", "The infundibulum"],
    "It is the 'neck' of the uterus — the word means neck.",
    "The **cervix** is the narrow neck of the uterus projecting into the vagina; its canal is the "
    "route sperm enter and a baby exits. The **fundus** is the rounded top, the **body** is the "
    "main portion.",
)

Q(
    TOPIC_REPRO,
    "What is the general term for the female external genitalia?",
    "The vulva (pudendum)",
    ["The perineum", "The vestibule", "The uterus"],
    "It refers to all the external structures collectively, not one of them.",
    "The **vulva** includes the mons pubis, labia majora and minora, clitoris, vestibule and "
    "greater vestibular glands. The vestibule is only the space enclosed by the labia minora.",
)

Q(
    TOPIC_REPRO,
    "What are the three layers of the uterine wall and their functions?",
    "Perimetrium (outer serous covering), myometrium (thick smooth muscle that contracts during labor), and endometrium (inner mucosa where implantation occurs and which is shed during menstruation)",
    [
        "Endometrium (outer covering), myometrium (middle mucosa), perimetrium (inner muscle)",
        "Mucosa, submucosa, and muscularis, as in the digestive tract",
        "Visceral peritoneum, parietal peritoneum, and mesometrium",
    ],
    "Work from outside in — and remember which layer menstruation sheds.",
    "From the outside in: **perimetrium** (serosa), **myometrium** (three layers of smooth muscle "
    "producing labor contractions), and **endometrium** (the mucosa; its functional layer is "
    "rebuilt and shed each cycle, and it is where implantation occurs).",
)

Q(
    TOPIC_REPRO,
    "What is the **corpus luteum** and what does it do?",
    "The hormone-secreting structure formed from the ruptured follicle after ovulation; it secretes progesterone and some estrogen to maintain the endometrium",
    [
        "The immature follicle that contains the developing oocyte before ovulation",
        "The scar tissue left in the ovary after a follicle degenerates",
        "The structure in the uterine wall where the embryo implants",
    ],
    "It forms *after* ovulation and its main product prepares the uterus for a possible pregnancy.",
    "After the LH surge ruptures the follicle, the remaining granulosa and thecal cells become the "
    "**corpus luteum**, an endocrine structure secreting **progesterone** (and estrogen) that "
    "sustains the endometrium during the luteal/secretory phase.",
)

Q(
    TOPIC_REPRO,
    "What does the corpus luteum become if implantation does **not** occur?",
    "The corpus albicans, a white scar of connective tissue",
    [
        "A new primary follicle ready for the next cycle",
        "The placenta",
        "The endometrium's functional layer",
    ],
    "'Albicans' means white — think scar tissue.",
    "Without implantation (and without hCG to rescue it), the corpus luteum degenerates after "
    "about 10–14 days into the **corpus albicans**. Progesterone falls, the functional layer of "
    "the endometrium breaks down, and menstruation begins.",
)

Q(
    TOPIC_REPRO,
    "What are the three stages of the ovarian cycle, and about how long is the cycle?",
    "Follicular phase, ovulation, and luteal phase — averaging about 28 days",
    [
        "Menstrual, proliferative, and secretory phases — averaging about 28 days",
        "Follicular phase, luteal phase, and menstruation — averaging about 14 days",
        "Proliferative, ovulation, and secretory phases — averaging about 40 days",
    ],
    "Careful: one of the distractors names the *uterine* cycle instead.",
    "The **ovarian cycle** is the **follicular phase** (days 1–13, follicle maturation), "
    "**ovulation** (~day 14), and the **luteal phase** (days 15–28, corpus luteum active), "
    "averaging **28 days**. The menstrual/proliferative/secretory sequence is the *uterine* cycle.",
)

Q(
    TOPIC_REPRO,
    "What are the three stages of the **uterine (menstrual) cycle**?",
    "Menstrual phase, proliferative phase, and secretory phase",
    [
        "Follicular phase, ovulation, and luteal phase",
        "Menstrual phase, ovulation, and luteal phase",
        "Proliferative phase, secretory phase, and implantation phase",
    ],
    "These describe what the *uterine lining* is doing, not what the ovary is doing.",
    "The **uterine cycle**: **menstrual phase** (days 1–5, functional layer shed), "
    "**proliferative phase** (days 6–14, endometrium rebuilt under estrogen), and **secretory "
    "phase** (days 15–28, endometrium enriched under progesterone).",
)

Q(
    TOPIC_REPRO,
    "Which stages of the ovarian and uterine cycles occur at the same time?",
    "The follicular phase coincides with the menstrual and proliferative phases; the luteal phase coincides with the secretory phase",
    [
        "The follicular phase coincides with the secretory phase; the luteal phase coincides with the proliferative phase",
        "The luteal phase coincides with the menstrual phase; ovulation coincides with the secretory phase",
        "The follicular phase coincides with the luteal phase; the proliferative phase coincides with menstruation",
    ],
    "Ovulation at day 14 is the dividing line for both cycles — line up what happens before and after.",
    "Before ovulation, the ovary is in the **follicular** phase while the uterus menstruates and "
    "then proliferates (estrogen-driven). After ovulation, the **luteal** phase runs alongside the "
    "**secretory** phase (progesterone-driven).",
)

Q(
    TOPIC_REPRO,
    "Which hormones stimulate the proliferative and secretory phases of the uterine cycle?",
    "Estrogen stimulates the proliferative phase; progesterone stimulates the secretory phase",
    [
        "Progesterone stimulates the proliferative phase; estrogen stimulates the secretory phase",
        "FSH stimulates the proliferative phase; LH stimulates the secretory phase",
        "LH stimulates both phases",
    ],
    "Match each hormone to the ovarian structure making it: follicle first, corpus luteum second.",
    "**Estrogen** from the growing follicles rebuilds the endometrium in the **proliferative** "
    "phase. **Progesterone** from the corpus luteum turns it into a secretory, glycogen-rich "
    "tissue in the **secretory** phase.",
)

Q(
    TOPIC_REPRO,
    "Where does fertilization normally take place?",
    "In the ampulla (upper third) of the uterine (fallopian) tube",
    ["In the uterus", "In the ovary", "In the cervix"],
    "Sperm meet the oocyte on its way *down* the tube, not after it arrives.",
    "Fertilization normally occurs in the **ampulla of the uterine tube**, within about 12–24 "
    "hours of ovulation. The resulting zygote takes several days to reach the uterus.",
)

Q(
    TOPIC_REPRO,
    "Where does the developing embryo implant after fertilization?",
    "In the endometrium of the uterus",
    ["In the myometrium of the uterus", "In the wall of the fallopian tube", "In the cervix"],
    "It implants in the layer built up during the proliferative and secretory phases.",
    "About 6–7 days after fertilization the blastocyst implants in the **endometrium** — which is "
    "exactly why that lining is rebuilt and enriched every cycle. Implantation elsewhere (usually "
    "the uterine tube) is an ectopic pregnancy.",
)

Q(
    TOPIC_REPRO,
    "Define zygote, embryo, and fetus.",
    "Zygote: the single fertilized egg cell. Embryo: weeks 1 through 8 of development. Fetus: from week 9 until birth",
    [
        "Zygote: weeks 1–8. Embryo: the fertilized egg. Fetus: the newborn after delivery",
        "Zygote: the unfertilized oocyte. Embryo: from week 9 to birth. Fetus: weeks 1–8",
        "Zygote: the implanted blastocyst. Embryo: the placenta. Fetus: the umbilical cord",
    ],
    "The switch from embryo to fetus happens at the end of week 8, when organ systems are laid down.",
    "A **zygote** is the diploid cell formed at fertilization. The **embryonic period** runs "
    "through week 8, when organogenesis occurs (and teratogen risk is highest). From **week 9** "
    "until birth, the developing human is a **fetus**, mainly growing and maturing.",
)

Q(
    TOPIC_REPRO,
    "Which two tests are used to detect cervical and breast cancer?",
    "The Pap smear (cervical) and the mammogram (breast)",
    [
        "The mammogram (cervical) and the Pap smear (breast)",
        "The Pap smear (cervical) and the PSA test (breast)",
        "The colposcopy (cervical) and the ultrasound (breast)",
    ],
    "One samples cells from the cervix; the other is an X-ray of breast tissue.",
    "A **Pap smear** collects cervical cells to detect precancerous and cancerous changes. A "
    "**mammogram** is a low-dose breast X-ray screening for tumors. (PSA screens the prostate.)",
)

Q(
    TOPIC_REPRO,
    "What is the correct pathway of sperm from production to exit?",
    "Seminiferous tubules → rete testis → epididymis → ductus (vas) deferens → ejaculatory duct → urethra → external urethral orifice",
    [
        "Seminiferous tubules → ductus deferens → epididymis → ejaculatory duct → urethra",
        "Epididymis → seminiferous tubules → rete testis → urethra → ejaculatory duct",
        "Seminiferous tubules → epididymis → urethra → ejaculatory duct → ductus deferens",
    ],
    "Sperm must mature before they travel — so the epididymis comes early, right after the testis.",
    "Sperm form in the **seminiferous tubules**, pass through the **rete testis** into the "
    "**epididymis** (maturation and storage), then up the **ductus deferens** through the "
    "spermatic cord, join the **ejaculatory duct** behind the bladder, and exit through the "
    "**urethra**. Mnemonic: SEVE(N) UP.",
)

Q(
    TOPIC_REPRO,
    "In which part of the testes does sperm **develop**?",
    "The seminiferous tubules",
    ["The epididymis", "The ductus deferens", "The rete testis"],
    "Spermatogenesis and sperm *maturation* happen in two different places — this is the first one.",
    "Spermatogenesis occurs in the **seminiferous tubules**, where sustentacular (Sertoli) cells "
    "nourish developing sperm and form the blood-testis barrier. Interstitial cells between the "
    "tubules make testosterone.",
)

Q(
    TOPIC_REPRO,
    "In which structure does sperm **mature** and gain motility?",
    "The epididymis",
    ["The seminiferous tubules", "The prostate gland", "The seminal vesicle"],
    "Sperm leaving the testis cannot yet swim — they need about 20 days in this coiled tube.",
    "Sperm mature in the **epididymis** over roughly 20 days, gaining motility and the ability to "
    "fertilize. It also stores them; its smooth muscle propels them into the ductus deferens "
    "during ejaculation.",
)

Q(
    TOPIC_REPRO,
    "What are the components of semen?",
    "Sperm plus secretions from the seminal vesicles, the prostate gland, and the bulbourethral glands",
    [
        "Sperm plus secretions from the epididymis and the kidneys",
        "Sperm plus urine and mucus from the urethra",
        "Sperm plus secretions from the testes and the adrenal glands",
    ],
    "Three accessory glands contribute fluid; the largest share is fructose-rich.",
    "Semen is sperm suspended in accessory-gland fluid: **seminal vesicles** (~60%, alkaline and "
    "fructose-rich to fuel sperm), **prostate** (~30%, milky and slightly acidic, enhancing "
    "motility), and **bulbourethral glands** (mucus that lubricates and neutralizes residual "
    "urethral acidity).",
)

Q(
    TOPIC_REPRO,
    "What is the function of the **seminal vesicle** secretion?",
    "An alkaline, fructose-rich fluid that provides energy for sperm and neutralizes acidity — about 60% of semen volume",
    [
        "A milky acidic fluid making up about 30% of semen volume",
        "A mucus secreted before ejaculation to lubricate the urethra",
        "The fluid in which sperm mature and gain motility over about 20 days",
    ],
    "Which gland provides the sugar that fuels sperm motility?",
    "The **seminal vesicles** contribute roughly **60%** of semen: alkaline fluid with **fructose** "
    "for ATP production, prostaglandins, and clotting proteins. The prostate contributes the milky "
    "~30%, and the bulbourethral glands the pre-ejaculatory mucus.",
)

Q(
    TOPIC_REPRO,
    "What is the function of the **scrotum**?",
    "It holds the testes outside the body cavity and regulates their temperature, keeping them about 3°C below core body temperature for sperm production",
    [
        "It produces the fluid that nourishes sperm",
        "It stores mature sperm until ejaculation",
        "It produces testosterone under the influence of LH",
    ],
    "Sperm production fails at core body temperature — so location matters.",
    "The **scrotum** keeps the testes ~3°C cooler than the core, which spermatogenesis requires. "
    "The **dartos** and **cremaster** muscles adjust position with temperature. Sperm are stored "
    "in the epididymis; testosterone comes from the interstitial cells.",
)

Q(
    TOPIC_REPRO,
    "Which erectile bodies are found in the penis?",
    "Two corpora cavernosa dorsally and one corpus spongiosum ventrally, which surrounds the urethra",
    [
        "Two corpora spongiosa dorsally and one corpus cavernosum ventrally",
        "One corpus cavernosum and one corpus spongiosum, both surrounding the urethra",
        "Three corpora cavernosa, none of which contain the urethra",
    ],
    "Only one of the three carries the urethra — and it must stay open during erection.",
    "The penis contains paired dorsal **corpora cavernosa** and a single ventral **corpus "
    "spongiosum** that encloses the spongy urethra and expands distally to form the **glans "
    "penis**. The corpus spongiosum stays less rigid so the urethra remains patent.",
)

Q(
    TOPIC_REPRO,
    "What is the function of the **greater vestibular (Bartholin's) glands**?",
    "They secrete mucus that lubricates the vaginal vestibule",
    [
        "They produce the ova released at ovulation",
        "They secrete estrogen and progesterone",
        "They form the outer serous layer of the uterus",
    ],
    "They are the female homologue of the male bulbourethral glands, with the same job.",
    "The **greater vestibular glands** flank the vaginal orifice and release lubricating mucus "
    "into the vestibule. They correspond developmentally to the male **bulbourethral glands**.",
)

Q(
    TOPIC_REPRO,
    "Which male accessory gland surrounds the urethra just inferior to the bladder?",
    "The prostate gland",
    ["The seminal vesicle", "The bulbourethral gland", "The epididymis"],
    "Because it encircles the urethra, its enlargement makes urination difficult in older men.",
    "The **prostate** encircles the prostatic urethra beneath the bladder and contributes ~30% of "
    "semen. Benign prostatic hyperplasia constricts the urethra, which is why prostate enlargement "
    "presents as urinary difficulty.",
)


def build_bank(rng: random.Random) -> List[Question]:
    """Return a fresh copy of the bank (copies so option shuffling is safe)."""
    return [dict(q, options=list(q["options"])) for q in BANK]
