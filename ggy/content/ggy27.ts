/**
 * Content for the Good Governance Yatra'27 page, from the "GGY'27 Webpage
 * (Changes)" brief and the photographs supplied with it (Referencs/Docs).
 *
 * Copy is reproduced as given in the brief. Where the brief says a text is
 * still to come (descriptions for Key Visits, the state stops), the field is
 * null and the page shows nothing invented in its place.
 */

const IMG = "/images/ggy27";

export type Pic = { src: string; alt: string; width: number; height: number };

/* ------------------------------------------------------------------ */
/* Key Visits and Interactions: "Beyond the Map Lies Real Learning"     */
/* Descriptions to be supplied by Aravind Natarajan.                    */
/* ------------------------------------------------------------------ */

export const keyVisits: { name: string; text: string | null; photo: Pic; fit?: "contain" }[] = [
  {
    name: "Ministerial Interactions",
    text: null,
    photo: { src: `${IMG}/visits/ministerial-interactions.jpg`, alt: "Delegates around a conference table with ministers and officials, presentation screens behind them.", width: 1600, height: 710 },
  },
  {
    name: "Key Infrastructure Visits",
    text: null,
    photo: { src: `${IMG}/visits/reflections-on-mahakumbh-2025.jpg`, alt: "An aerial view of the Mahakumbh 2025 camp at Prayagraj: rows of tents and pontoon bridges along the river.", width: 1600, height: 984 },
  },
  {
    name: "Governance Best Practices",
    text: null,
    photo: { src: `${IMG}/visits/best-governance-practices.jpg`, alt: "The Uttar Pradesh Vidhan Bhavan in Lucknow, a domed legislative building, across its lawns.", width: 1600, height: 900 },
  },
  {
    name: "Building of GIFT City",
    text: null,
    photo: { src: `${IMG}/visits/infrastructure-projects.jpg`, alt: "A multi-level highway interchange curving past new towers at dawn.", width: 1600, height: 1196 },
  },
  {
    name: "Industrial Corridor Insights",
    text: null,
    photo: { src: `${IMG}/visits/upeida-industrial-corridor.jpg`, alt: "Logo of UPEIDA, the Uttar Pradesh Expressways Industrial Development Authority.", width: 1600, height: 781 },
    fit: "contain",
  },
  {
    name: "Cultural Insights",
    text: null,
    photo: { src: `${IMG}/visits/cultural-transformation.jpg`, alt: "Priests performing the evening aarti on the ghats, lamps raised in tiers of flame.", width: 1600, height: 1062 },
  },
];

/* ------------------------------------------------------------------ */
/* Interact & Learn: the people side of the Yatra.                      */
/* Replaces "Guided Discovery". Every line is the brochure's own: p.10  */
/* (the programme) and p.3 (the takeaways), and p.7 for the peers.      */
/* ------------------------------------------------------------------ */

export const interactLearn: { name: string; who: string; text: string; src: string; photo: Pic }[] = [
  {
    name: "Policy architects",
    who: "Policymakers and grassroots workers",
    text: "Interaction with the best performing policymakers & grassroots workers.",
    src: "Brochure, p.10",
    photo: { src: `${IMG}/brochure/interaction-with-policy-architects.jpg`, alt: "Delegates seated around a long table in a panelled hall, in conversation with officials.", width: 1800, height: 1013 },
  },
  {
    name: "Role models",
    who: "The minds behind governance projects",
    text: "Learn from the best minds behind impactful governance projects.",
    src: "Brochure, p.3",
    photo: { src: `${IMG}/brochure/conference.jpg`, alt: "Delegates around a conference table in a session room.", width: 1800, height: 1350 },
  },
  {
    name: "Grassroots leaders",
    who: "Bharat, from the ground up",
    text: "Deepen your understanding of Bharat through insights from grassroots leaders.",
    src: "Brochure, p.3",
    photo: { src: `${IMG}/brochure/ggy-4.jpg`, alt: "Delegates seated on a lawn, listening to a speaker under the trees.", width: 1800, height: 1078 },
  },
  {
    name: "Mentors",
    who: "Leading policy professionals",
    text: "Shape your career with guidance from leading policy professionals.",
    src: "Brochure, p.3",
    photo: { src: `${IMG}/brochure/shantanu-gupta-5.jpg`, alt: "Shantanu Gupta, Yatra leader, speaking to delegates in a lecture hall.", width: 1800, height: 1199 },
  },
  {
    name: "Fellow delegates",
    who: "The cohort you travel with",
    text: "Ask questions and interact with the site and its environment. Discuss, chat and reflect with your peers.",
    src: "Brochure, p.7",
    photo: { src: `${IMG}/brochure/ggy-1.jpg`, alt: "A large cohort of delegates in yellow scarves, posing together.", width: 1800, height: 642 },
  },
];

/* ------------------------------------------------------------------ */
/* Field Visits & Project Experience: the doing side of the Yatra.      */
/* The parts of the programme on brochure p.10 (Conferences removed),  */
/* with Case Studies in the fuller words of p.3, and the certificate    */
/* from the GGY'27 brief.                                               */
/* ------------------------------------------------------------------ */

export const fieldWork: { name: string; text: string | null; note?: "workshops"; photo: Pic }[] = [
  {
    name: "Field Visit",
    text: "Live exposure to last-mile governance institutions and interaction with stakeholders.",
    photo: { src: `${IMG}/brochure/field-visit.jpg`, alt: "Delegates gathered under a spreading banyan tree on a field visit.", width: 1800, height: 1346 },
  },
  {
    name: "Project Experience",
    text: "Learning opportunities for knowing the intricacies of governance from pioneers.",
    photo: { src: `${IMG}/brochure/project-experience.jpg`, alt: "Delegates around a long table in a government meeting room.", width: 1800, height: 1197 },
  },
  {
    name: "Case Studies",
    text: "Encounter authentic local problems, construct novel hypotheses, test solutions, and collaborate to better understand the world around you.",
    photo: { src: `${IMG}/brochure/case-study.jpg`, alt: "Delegates talking with a woman at a village workshop during a case study.", width: 1800, height: 1350 },
  },
  {
    name: "Workshops",
    text: null,
    note: "workshops",
    photo: { src: `${IMG}/brochure/workshop.jpg`, alt: "A workshop in a lecture hall, delegates facing a projected slide.", width: 1800, height: 1346 },
  },
];

export const certification =
  "A “Certificate of Completion” will be awarded to all delegates upon successfully completing the entire yatra and submitting the required case study projects and assignments issued by Rishihood University.";

/* ------------------------------------------------------------------ */
/* The alumni network, as the brochure's "Impact Legacy" describes it,  */
/* without the alumni count (the sources disagree on it).              */
/* ------------------------------------------------------------------ */

export const alumniNetwork = "Lifelong learning, with city meetups, networking dinners, online discussions and annual retreats.";

/* ------------------------------------------------------------------ */
/* Hear from our GGY Alumni                                             */
/* ------------------------------------------------------------------ */

export const alumniVideos: { name: string; year: string; id: string; title: string }[] = [
  { name: "Divya Rai", year: "2015", id: "mcSUeQI2tik", title: "Good Governance Yatra: Divya shares her experience" },
  { name: "Shreemathi Tumkur", year: "2015", id: "CP2zZaHKb7M", title: "Good Governance Yatra: Shreemathi shares her experience" },
  { name: "Rohan Maheshwari", year: "2016", id: "2u0m9S1VMRk", title: "Rohan Maheshwari shares his experiences: Good Governance Yatra" },
  { name: "Akanksha Sangwan", year: "2016", id: "nJmMLWxkreY", title: "Aakanksha shares her experiences: Good Governance Yatra" },
  { name: "Drishti Rastogi", year: "2016", id: "VJRXwVcHrdk", title: "Drishti shares her experiences: Good Governance Yatra" },
  { name: "Raashid", year: "2016", id: "cuzeOimCoI4", title: "Raashid shares his experiences: Good Governance Yatra" },
  { name: "Nitansha Bansal", year: "2017", id: "NQAd2V2ryMg", title: "Good Governance Yatra 2017: Nitansha Bansal shares her experience" },
  { name: "Pranav Gupta", year: "2017", id: "6wNf5Bd1DtM", title: "Good Governance Yatra 2017: Pranav Gupta shares his experience" },
  { name: "Saakshi Agarwal", year: "2017", id: "Qpj2J4JxrKM", title: "Good Governance Yatra 2017: Saakshi Agarwal shares her experience" },
];

/* ------------------------------------------------------------------ */
/* Past editions: a photograph of a famous place on each route          */
/* Keyed by year, plus the season where a year had two editions.        */
/* ------------------------------------------------------------------ */

export const editionPhotos: Record<string, Pic> = {
  "2015": { src: `${IMG}/editions/ggy-2015-image.jpg`, alt: "A palace of the Gujarat route, with domes and a clock tower, across its lawns.", width: 1400, height: 793 },
  "2016 Summer": { src: `${IMG}/editions/ggy-2016-summer.jpg`, alt: "The Buddha statue on Hussain Sagar lake in Hyderabad at dusk.", width: 1400, height: 933 },
  "2016 Winter": { src: `${IMG}/editions/ggy-2016-winter.jpg`, alt: "Stone temple towers in Odisha at dusk.", width: 1400, height: 787 },
  "2017": { src: `${IMG}/editions/ggy-2017.jpg`, alt: "Ancient brick ruins on the Bihar route.", width: 1400, height: 933 },
  "2018": { src: `${IMG}/editions/ggy-2018.jpg`, alt: "A green headland above a turquoise sea on the western coast.", width: 1400, height: 787 },
  "2019": { src: `${IMG}/editions/ggy-2019.jpg`, alt: "The pink sandstone facade of the Hawa Mahal in Jaipur.", width: 1400, height: 1050 },
  "2025": { src: `${IMG}/route/kashi-corridor-leg.jpg`, alt: "The Kashi Vishwanath corridor in Varanasi, lit at night.", width: 1400, height: 788 },
  "2021": { src: `${IMG}/editions/ggy-2021.jpg`, alt: "A green Himalayan valley beneath snow peaks.", width: 1400, height: 787 },
};

/* ------------------------------------------------------------------ */
/* Past governance role models: one photograph per name on brochure    */
/* p.10, keyed by the name exactly as content/ggy.ts prints it.         */
/* ------------------------------------------------------------------ */

const rm = (file: string, alt: string, width: number, height: number): Pic => ({ src: `${IMG}/role-models/${file}.jpg`, alt, width, height });

export const portraits: Record<string, Pic> = {
  "Late Shri Pranab Mukherjee": rm("pranab-mukherjee", "Portrait of Pranab Mukherjee.", 457, 640),
  "Shri Arun Maira": rm("arun-maira", "Portrait of Arun Maira.", 640, 426),
  "Shri Saurabh Bhai Patel": rm("saurabh-bhai-patel", "Portrait of Saurabh Bhai Patel.", 640, 384),
  "Shri Aman Singh": rm("aman-singh", "Portrait of Aman Singh.", 640, 640),
  "Shri Basavaraj Patil": rm("basavaraj-patil", "Portrait of Basavaraj Patil.", 640, 640),
  "Dr Raman Singh": rm("raman-singh", "Portrait of Raman Singh.", 462, 640),
  "Shri Pratyaya Amrit": rm("pratyaya-amrit", "Portrait of Pratyaya Amrit.", 640, 480),
  "Smt. Vasuben Trivedi": rm("vasuben-trivedi", "Portrait of Vasuben Trivedi.", 640, 640),
  "Smt. Nidhi Kamdar": rm("nidhi-kamdar", "Portrait of Nidhi Kamdar.", 640, 463),
  "Shri Anna Hazare": rm("anna-hazare", "Portrait of Anna Hazare.", 482, 640),
  "Shri Ajoy Mehta": rm("ajoy-mehta", "Portrait of Ajoy Mehta.", 570, 640),
  "Shri Ananth Kumar": rm("ananth-kumar", "Portrait of Ananth Kumar.", 540, 640),
  "Shri TR Raghunandan": rm("raghunandan", "Portrait of T R Raghunandan.", 640, 640),
  "Shri Avinash Mohanty": rm("avinash-mohanty", "Portrait of Avinash Mohanty.", 640, 640),
};

/* ------------------------------------------------------------------ */
/* GGY Star Alums: names and photographs as supplied with the brief.    */
/* Their roles are not given, so none are shown.                        */
/* ------------------------------------------------------------------ */

export const starAlums: { name: string; photo: Pic }[] = [
  { name: "Dr. Jigar Inamdar", photo: { src: `${IMG}/alums/dr-jigar-inamdar.jpg`, alt: "Dr. Jigar Inamdar speaking at a lectern.", width: 800, height: 533 } },
  { name: "Shishu Ranjan", photo: { src: `${IMG}/alums/shishu-ranjan.jpg`, alt: "Portrait of Shishu Ranjan.", width: 800, height: 800 } },
  { name: "Srutanjay Narayanan", photo: { src: `${IMG}/alums/srutanjay-narayanan.jpg`, alt: "Portrait of Srutanjay Narayanan.", width: 800, height: 800 } },
  { name: "Suyash Pande", photo: { src: `${IMG}/alums/suyash-pande.jpg`, alt: "Portrait of Suyash Pande.", width: 800, height: 800 } },
  { name: "Vignesh Venkatachalam", photo: { src: `${IMG}/alums/vignesh-venkatachalam.jpg`, alt: "Portrait of Vignesh Venkatachalam.", width: 800, height: 800 } },
];

/* ------------------------------------------------------------------ */
/* Institution logos supplied with the brief for the alumni section.    */
/* ------------------------------------------------------------------ */

/** invert: the mark is reversed out of a dark square, so it is printed inverted. */
const logo = (file: string, name: string, width: number, height: number, invert = false) => ({ src: `${IMG}/logos/${file}`, name, width, height, invert });

export const institutionLogos = [
  logo("brookings-logo.png", "Brookings", 200, 200, true),
  logo("unicef-logo.png", "UNICEF", 348, 320),
  logo("google-logo.png", "Google", 900, 675),
  logo("capacity-building-commission-logo.png", "Capacity Building Commission", 1024, 423),
  logo("microsoft.png", "Microsoft", 371, 136),
  logo("unesco-logo.png", "UNESCO", 2400, 2400),
  logo("piramal-foundation.png", "Piramal Foundation", 225, 225),
  logo("university-of-bath.png", "University of Bath", 351, 144),
  logo("indian-political-action-committee-i-pac.jpg", "Indian Political Action Committee (I-PAC)", 237, 212),
  logo("hp-logo.png", "HP", 360, 180),
  logo("startup-india-govt-of-india.jpg", "Startup India, Government of India", 480, 360),
  logo("primus-partners.jpg", "Primus Partners", 225, 225),
];

/* ------------------------------------------------------------------ */
/* The journey: the tentative places, in the order of travel.           */
/*                                                                      */
/* Gujarat: the stops given by the GGY team (night stays marked).       */
/* Maharashtra: the concept note's proposed plan for Mumbai and Nashik  */
/* (dates tentative, "can be changed based on discussion").             */
/* Goa: PLACEHOLDER stops, not supplied by the team. They are marked    */
/* `indicative` and shown as such; replace them when the Goa leg is     */
/* confirmed.                                                           */
/*                                                                      */
/* Each place is pinned at its town's coordinates; stops in the same    */
/* town share a pin. `side` is where its label sits beside the pin.     */
/* ------------------------------------------------------------------ */

export type JourneyStop = { name: string; note?: string; night?: boolean };
export type JourneyPlace = {
  name: string;
  iso: "IN-GJ" | "IN-MH" | "IN-GA";
  lon: number;
  lat: number;
  side: "left" | "right";
  stops: JourneyStop[];
  indicative?: boolean;
};

export const journeyPlaces: JourneyPlace[] = [
  {
    name: "Gandhinagar",
    iso: "IN-GJ",
    lon: 72.66,
    lat: 23.2,
    side: "right",
    stops: [{ name: "GIFT City", note: "CM / Vidhan Sabha Speaker" }, { name: "Vidya Samiksha Kendra" }, { name: "Mahatma Mandir" }],
  },
  {
    name: "Ahmedabad",
    iso: "IN-GJ",
    lon: 72.58,
    lat: 23.03,
    side: "left",
    stops: [{ name: "Sabarmati Riverfront" }, { name: "ASI", night: true }],
  },
  { name: "Anand", iso: "IN-GJ", lon: 72.95, lat: 22.56, side: "right", stops: [{ name: "Amul" }] },
  {
    name: "Ekta Nagar",
    iso: "IN-GJ",
    lon: 73.72,
    lat: 21.84,
    side: "right",
    stops: [{ name: "Statue of Unity", night: true }, { name: "Art of Living Ashram", night: true }],
  },
  { name: "Surat", iso: "IN-GJ", lon: 72.83, lat: 21.17, side: "left", stops: [{ name: "Diamond Room" }] },
  { name: "Nashik", iso: "IN-MH", lon: 73.79, lat: 20.0, side: "right", stops: [{ name: "Nashik Kumbh" }] },
  {
    name: "Mumbai",
    iso: "IN-MH",
    lon: 72.86,
    lat: 19.02,
    side: "left",
    stops: [
      { name: "Viksit Maharashtra Mission", note: "Interaction with the CEO" },
      { name: "Mumbai Police HQ", note: "Integrated command room" },
      { name: "CM War Room" },
      { name: "BMC HQ", note: "Interaction with the Commissioner; 1916 command room" },
      { name: "Metro, Coastal Road and Atal Setu", note: "Construction sites" },
      { name: "Mumbai local command room" },
      { name: "BharatGen, IIT Bombay" },
      { name: "Bhandup water treatment plant" },
      { name: "National Stock Exchange" },
    ],
  },
  { name: "Mopa", iso: "IN-GA", lon: 73.87, lat: 15.74, side: "right", stops: [{ name: "Manohar International Airport" }], indicative: true },
  { name: "Porvorim", iso: "IN-GA", lon: 73.82, lat: 15.53, side: "left", stops: [{ name: "Goa Legislative Assembly" }], indicative: true },
  { name: "Old Goa", iso: "IN-GA", lon: 73.91, lat: 15.5, side: "right", stops: [{ name: "Basilica of Bom Jesus" }], indicative: true },
];

/* ------------------------------------------------------------------ */
/* Contact, as given for the bottom of the page                         */
/* ------------------------------------------------------------------ */

export const contact27 = {
  email: "ggy@rashtram.org",
  phoneDisplay: "+91 72989 82104",
  phoneHref: "tel:+917298982104",
  phoneName: "Saurabh Basu Chowdhury",
  address: "Rishihood University, NH 44, Sonipat (Delhi NCR)",
  copyright: "© 2026 Rishihood University. All rights reserved.",
};
