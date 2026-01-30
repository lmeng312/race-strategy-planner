// Mock data for Partner Portal

export const partnerProfiles = {
  raceOrganizer: {
    id: "partner_1",
    name: "Big Sur Marathon Foundation",
    type: "race_organizer",
    email: "events@bsim.org"
  },
  brand: {
    id: "partner_2",
    name: "Brooks Running",
    type: "brand",
    email: "partnerships@brooksrunning.com"
  }
};

export const campaigns = [
  // Race Organizer Campaigns
  {
    id: "campaign_1",
    partnerId: "partner_1",
    partnerName: "Big Sur Marathon Foundation",
    name: "Big Sur Marathon 2025",
    type: "race",
    status: "active",
    event: {
      name: "Big Sur Marathon",
      date: "2025-04-27",
      type: "road_race",
      distance: "26.2 mi",
      location: "Big Sur, CA",
      registrationUrl: "https://www.bsim.org"
    },
    audience: {
      size: 8450,
      filters: {
        geography: { type: "region", value: "San Francisco Bay Area", radius: 100 },
        sport: ["running"],
        distanceRange: { min: 10, max: 26.2 },
        trainingActivity: ["new_to_racing", "active_race_participant"]
      }
    },
    performance: {
      impressions: 12445,
      clicks: 421,
      signups: 187,
      participants: 23,
      spend: 487,
      ctr: 3.38,
      participationRate: 1.50,
      costPerSignup: 2.60
    },
    budget: {
      total: 2500,
      model: "CPC",
      costPerClick: 1.50
    },
    createdAt: "2025-01-15",
    startDate: "2025-01-15",
    endDate: "2025-04-26"
  },
  {
    id: "campaign_2",
    partnerId: "partner_1",
    partnerName: "Big Sur Marathon Foundation",
    name: "Trail Series Pass",
    type: "race",
    status: "active",
    event: {
      name: "Trail Series Pass",
      date: "2025-06-01",
      type: "trail_race",
      distance: "Various",
      location: "Monterey County, CA",
      registrationUrl: "https://www.bsim.org/trail-series"
    },
    audience: {
      size: 5240,
      filters: {
        geography: { type: "region", value: "Central Coast", radius: 75 },
        sport: ["running"],
        terrain: ["trail"],
        trainingActivity: ["challenge_enthusiast", "regular_participant"]
      }
    },
    performance: {
      impressions: 8392,
      clicks: 267,
      signups: 98,
      participants: 12,
      spend: 312,
      ctr: 3.18,
      participationRate: 1.17,
      costPerSignup: 3.18
    },
    budget: {
      total: 1500,
      model: "CPC",
      costPerClick: 1.50
    },
    createdAt: "2025-02-01",
    startDate: "2025-02-01",
    endDate: "2025-05-31"
  },
  // Brooks Running Campaigns
  {
    id: "campaign_3",
    partnerId: "partner_2",
    partnerName: "Brooks Running",
    name: "December 10K x Brooks Challenge",
    type: "challenge",
    status: "active",
    event: {
      name: "December 10K x Brooks Challenge",
      date: "2025-12-01",
      endDate: "2025-12-31",
      type: "challenge",
      distance: "10K total",
      location: "Virtual",
      registrationUrl: "https://www.strava.com/challenges/brooks-december-10k"
    },
    audience: {
      size: 24340,
      filters: {
        geography: { type: "nationwide", cities: ["Seattle", "Portland", "San Francisco", "Denver", "Boston"] },
        sport: ["running"],
        weeklyMileage: { min: 10, max: 50 },
        brandAffinity: ["uses_brooks_gear"],
        trainingActivity: ["challenge_enthusiast", "regular_participant"]
      }
    },
    performance: {
      impressions: 24567,
      clicks: 2456,
      signups: 1023,
      participants: 487,
      completions: 156,
      spend: 1534,
      ctr: 10.0,
      participationRate: 4.16,
      signupConversionRate: 41.6,
      completionRate: 32.0,
      costPerSignup: 1.50
    },
    budget: {
      total: 5000,
      model: "CPS",
      costPerSignup: 1.50
    },
    rewards: ["Digital badge", "20% off Brooks gear", "Prize drawing entry"],
    createdAt: "2025-11-01",
    startDate: "2025-11-15",
    endDate: "2025-11-30"
  },
  {
    id: "campaign_4",
    partnerId: "partner_2",
    partnerName: "Brooks Running",
    name: "Brooks Adrenaline GTS 25 Challenge",
    type: "challenge",
    status: "active",
    event: {
      name: "Brooks Adrenaline GTS 25 Challenge",
      date: "2025-11-01",
      endDate: "2025-11-30",
      type: "challenge",
      distance: "25 miles total",
      location: "Virtual",
      registrationUrl: "https://www.strava.com/challenges/brooks-adrenaline-gts-25"
    },
    audience: {
      size: 18920,
      filters: {
        geography: { type: "nationwide", cities: ["Seattle", "Portland", "San Francisco", "Denver", "Boston", "Chicago"] },
        sport: ["running"],
        weeklyMileage: { min: 15, max: 60 },
        brandAffinity: ["uses_brooks_gear", "follows_brooks"],
        trainingActivity: ["challenge_enthusiast"]
      }
    },
    performance: {
      impressions: 19234,
      clicks: 1847,
      signups: 845,
      participants: 512,
      completions: 234,
      spend: 1268,
      ctr: 9.6,
      participationRate: 4.39,
      signupConversionRate: 45.7,
      completionRate: 45.7,
      costPerSignup: 1.50
    },
    budget: {
      total: 4000,
      model: "CPS",
      costPerSignup: 1.50
    },
    rewards: ["Digital badge", "Exclusive discount", "Early access to GTS 25"],
    createdAt: "2025-10-01",
    startDate: "2025-10-15",
    endDate: "2025-10-31"
  },
  {
    id: "campaign_5",
    partnerId: "partner_2",
    partnerName: "Brooks Running",
    name: "November 5K x Brooks Challenge",
    type: "challenge",
    status: "active",
    event: {
      name: "November 5K x Brooks Challenge",
      date: "2025-11-01",
      endDate: "2025-11-30",
      type: "challenge",
      distance: "5K total",
      location: "Virtual",
      registrationUrl: "https://www.strava.com/challenges/brooks-november-5k"
    },
    audience: {
      size: 32150,
      filters: {
        geography: { type: "nationwide" },
        sport: ["running"],
        weeklyMileage: { min: 5, max: 30 },
        trainingActivity: ["challenge_curious", "new_to_challenges"]
      }
    },
    performance: {
      impressions: 15092,
      clicks: 1358,
      signups: 658,
      participants: 248,
      completions: 189,
      spend: 987,
      ctr: 9.0,
      participationRate: 4.36,
      signupConversionRate: 48.5,
      completionRate: 76.2,
      costPerSignup: 1.50
    },
    budget: {
      total: 3000,
      model: "CPS",
      costPerSignup: 1.50
    },
    rewards: ["Digital badge", "15% off discount", "Weekly motivation emails"],
    createdAt: "2025-10-15",
    startDate: "2025-10-25",
    endDate: "2025-10-31"
  }
];

export const performanceOverTime = [
  { date: "Dec 1", impressions: 650, clicks: 65, signups: 28 },
  { date: "Dec 3", impressions: 780, clicks: 78, signups: 34 },
  { date: "Dec 5", impressions: 920, clicks: 92, signups: 41 },
  { date: "Dec 7", impressions: 850, clicks: 85, signups: 38 },
  { date: "Dec 9", impressions: 1100, clicks: 110, signups: 49 },
  { date: "Dec 11", impressions: 1050, clicks: 105, signups: 46 },
  { date: "Dec 13", impressions: 980, clicks: 98, signups: 43 },
  { date: "Dec 15", impressions: 1200, clicks: 120, signups: 52 },
  { date: "Dec 17", impressions: 1350, clicks: 135, signups: 60 },
  { date: "Dec 19", impressions: 1280, clicks: 128, signups: 57 },
  { date: "Dec 21", impressions: 1450, clicks: 145, signups: 64 },
  { date: "Dec 23", impressions: 1520, clicks: 152, signups: 68 },
  { date: "Dec 25", impressions: 890, clicks: 89, signups: 39 },
  { date: "Dec 27", impressions: 1380, clicks: 138, signups: 61 },
  { date: "Dec 29", impressions: 1550, clicks: 155, signups: 69 }
];

export const performanceByDay = [
  { day: "Mon", impressions: 3892, signups: 168 },
  { day: "Tue", impressions: 3456, signups: 145 },
  { day: "Wed", impressions: 3723, signups: 158 },
  { day: "Thu", impressions: 4134, signups: 182 },
  { day: "Fri", impressions: 3891, signups: 167 },
  { day: "Sat", impressions: 2650, signups: 112 },
  { day: "Sun", impressions: 2821, signups: 121 }
];

export const audienceBreakdown = [
  { name: "25-34", value: 41, color: "#FC4C02" },
  { name: "35-44", value: 29, color: "#FF7043" },
  { name: "18-24", value: 16, color: "#FF9A76" },
  { name: "45-54", value: 10, color: "#FFC1A9" },
  { name: "55+", value: 4, color: "#FFE8DC" }
];

export const userDistribution = [
  { name: "Challenge Enthusiast (10+)", value: 34, color: "#FC4C02" },
  { name: "Regular Participant (5-9)", value: 42, color: "#FF7043" },
  { name: "Challenge Curious (1-4)", value: 18, color: "#FF9A76" },
  { name: "New to Challenges", value: 6, color: "#FFC1A9" }
];

export const topCities = [
  { city: "Seattle", state: "WA", impressions: 4892, clicks: 489, signups: 289, participants: 89 },
  { city: "Portland", state: "OR", impressions: 3456, clicks: 346, signups: 178, participants: 67 },
  { city: "San Francisco", state: "CA", impressions: 3234, clicks: 323, signups: 156, participants: 54 },
  { city: "Denver", state: "CO", impressions: 2891, clicks: 289, signups: 145, participants: 48 },
  { city: "Boston", state: "MA", impressions: 2567, clicks: 257, signups: 132, participants: 43 },
  { city: "Chicago", state: "IL", impressions: 2234, clicks: 223, signups: 118, participants: 39 },
  { city: "Austin", state: "TX", impressions: 1987, clicks: 199, signups: 102, participants: 34 },
  { city: "Minneapolis", state: "MN", impressions: 1756, clicks: 176, signups: 91, participants: 28 },
  { city: "Washington", state: "DC", impressions: 1623, clicks: 162, signups: 83, participants: 25 },
  { city: "Los Angeles", state: "CA", impressions: 1498, clicks: 150, signups: 77, participants: 22 }
];

export const sampleAthleteProfiles = [
  {
    id: "anon_1",
    location: "Seattle, WA",
    sport: "Runner",
    avgWeeklyMileage: "20 mi/week",
    challengesCompleted: 8,
    activityLevel: "Challenge Enthusiast",
    note: "Recently trained for marathon"
  },
  {
    id: "anon_2",
    location: "Portland, OR",
    sport: "Runner",
    avgWeeklyMileage: "25 mi/week",
    challengesCompleted: 12,
    activityLevel: "Challenge Enthusiast",
    note: "Active early morning runner"
  },
  {
    id: "anon_3",
    location: "Denver, CO",
    sport: "Runner",
    avgWeeklyMileage: "15 mi/week",
    challengesCompleted: 5,
    activityLevel: "Regular Participant",
    note: "Weekend long runner"
  },
  {
    id: "anon_4",
    location: "San Francisco, CA",
    sport: "Runner",
    avgWeeklyMileage: "18 mi/week",
    challengesCompleted: 6,
    activityLevel: "Regular Participant",
    note: "Uses Brooks gear regularly"
  }
];

export const audienceFilters = {
  geography: {
    locationType: "region",
    region: "United States",
    cities: ["Seattle", "Portland", "San Francisco", "Denver", "Boston"],
    radius: 50
  },
  activityProfile: {
    primarySport: ["running"],
    weeklyMileage: { min: 10, max: 50 },
    frequency: "3+ times/week",
    runningTime: ["early_morning", "evening"]
  },
  engagementHistory: {
    brandAffinity: ["uses_brooks_gear"],
    challengeHistory: ["completed_3_plus"]
  },
  trainingActivity: ["challenge_enthusiast"],
  demographics: {
    ageRange: { min: 18, max: 70 },
    gender: "all"
  }
};

