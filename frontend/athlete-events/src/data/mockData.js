// Mock data for Athlete Events App

export const userProfile = {
  id: "user_123",
  name: "Alex Chen",
  location: { 
    city: "San Francisco", 
    state: "CA", 
    lat: 37.7749, 
    lon: -122.4194 
  },
  primarySport: "running",
  stats: {
    avgWeeklyDistance: 32.5,
    avgPace: "8:15/mi",
    recentPR: { distance: "10K", time: "45:23" }
  },
  challenges: ["spring_5k_2024", "marathon_training_2024"],
  following: 156,
  preferences: {
    showRecommendations: true,
    emailDigest: true,
    earlyBirdAlerts: true,
    lastCallReminders: true,
    eventTypes: ["road_race", "trail_race", "challenge"],
    maxDistance: 50,
    locationRadius: 50
  }
};

export const mockEvents = [
  {
    id: "event_1",
    name: "Bay to Breakers 12K",
    organizer: "Bay to Breakers Inc",
    date: "2025-05-18",
    location: { 
      city: "San Francisco", 
      venue: "Howard St Start", 
      distance: 8.2,
      state: "CA"
    },
    type: "road_race",
    distance: { value: 12, unit: "km" },
    registrationUrl: "https://www.baytobreakers.com",
    image: "https://images.unsplash.com/photo-1552674605-db6ffd4facb5?w=800",
    price: { early: 55, regular: 75, late: 95 },
    recommendationReason: "You're training for this distance",
    socialProof: {
      followingCount: 12,
      totalInterested: 234
    },
    saved: false,
    tags: ["Marathon", "Scenic"]
  },
  {
    id: "event_2",
    name: "Big Sur Marathon",
    organizer: "Big Sur Marathon Foundation",
    date: "2025-04-27",
    location: { 
      city: "Monterey", 
      venue: "Big Sur Coast", 
      distance: 75.3,
      state: "CA"
    },
    type: "road_race",
    distance: { value: 26.2, unit: "mi" },
    registrationUrl: "https://www.bsim.org",
    image: "https://images.unsplash.com/photo-1532444458054-01a7dd3e9fca?w=800",
    price: { early: 185, regular: 225, late: 250 },
    recommendationReason: "Popular with your club",
    socialProof: {
      followingCount: 8,
      totalInterested: 512
    },
    saved: true,
    tags: ["Marathon", "Scenic", "Challenging"]
  },
  {
    id: "event_3",
    name: "Marin Century Ride",
    organizer: "Marin Cyclists",
    date: "2025-06-08",
    location: { 
      city: "Marin", 
      venue: "Marin Headlands", 
      distance: 22.5,
      state: "CA"
    },
    type: "cycling",
    distance: { value: 100, unit: "mi" },
    registrationUrl: "https://www.marincyclists.com",
    image: "https://images.unsplash.com/photo-1541625602330-2277a4c46182?w=800",
    price: { early: 85, regular: 110, late: 135 },
    recommendationReason: "New challenge for you",
    socialProof: {
      followingCount: 5,
      totalInterested: 189
    },
    saved: false,
    tags: ["Gravel", "Century"]
  },
  {
    id: "event_4",
    name: "Mount Tam Trail Half Marathon",
    organizer: "Coastal Trail Runs",
    date: "2025-07-13",
    location: { 
      city: "Mill Valley", 
      venue: "Mount Tamalpais", 
      distance: 18.7,
      state: "CA"
    },
    type: "trail_race",
    distance: { value: 13.1, unit: "mi" },
    registrationUrl: "https://www.coastaltrailruns.com",
    image: "https://images.unsplash.com/photo-1551632811-561732d1e306?w=800",
    price: { early: 75, regular: 95, late: 115 },
    recommendationReason: "Based on your recent trail runs",
    socialProof: {
      followingCount: 15,
      totalInterested: 267
    },
    saved: false,
    tags: ["Trail Race", "Half Marathon"]
  },
  {
    id: "event_5",
    name: "Escape from Alcatraz Triathlon",
    organizer: "IMG Events",
    date: "2025-06-01",
    location: { 
      city: "San Francisco", 
      venue: "Aquatic Park", 
      distance: 12.1,
      state: "CA"
    },
    type: "triathlon",
    distance: { value: 1.5, unit: "mi" },
    registrationUrl: "https://www.escapefromalcatraztriathlon.com",
    image: "https://images.unsplash.com/photo-1476480862126-209bfaa8edc8?w=800",
    price: { early: 450, regular: 525, late: 600 },
    recommendationReason: "Challenging event nearby",
    socialProof: {
      followingCount: 3,
      totalInterested: 892
    },
    saved: false,
    tags: ["Sprint Tri", "Iconic"]
  },
  {
    id: "event_6",
    name: "Santa Cruz Gravel Grinder",
    organizer: "Santa Cruz Cycling Club",
    date: "2025-09-21",
    location: { 
      city: "Santa Cruz", 
      venue: "Wilder Ranch", 
      distance: 68.4,
      state: "CA"
    },
    type: "cycling",
    distance: { value: 75, unit: "mi" },
    registrationUrl: "https://www.santacruzgravel.com",
    image: "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800",
    price: { early: 95, regular: 120, late: 145 },
    recommendationReason: "Perfect distance for you",
    socialProof: {
      followingCount: 7,
      totalInterested: 156
    },
    saved: false,
    tags: ["Gravel", "Scenic"]
  },
  // Brooks Challenges
  {
    id: "challenge_1",
    name: "December 10K x Brooks Challenge",
    organizer: "Brooks Running",
    date: "2025-12-01",
    endDate: "2025-12-31",
    location: { 
      city: "Virtual", 
      venue: "Anywhere", 
      distance: 0,
      state: "Virtual"
    },
    type: "challenge",
    distance: { value: 10, unit: "km" },
    registrationUrl: "https://www.strava.com/challenges/brooks-december-10k",
    image: "https://images.unsplash.com/photo-1571008887538-b36bb32f4571?w=800",
    price: { early: 0, regular: 0, late: 0 },
    recommendationReason: "Great winter challenge",
    socialProof: {
      followingCount: 24,
      totalInterested: 487
    },
    saved: false,
    tags: ["Virtual", "10K Goal"],
    isBrandChallenge: true,
    brand: "Brooks Running",
    rewards: ["Digital badge", "20% off Brooks gear", "Prize drawing entry"]
  },
  {
    id: "challenge_2",
    name: "Brooks Adrenaline GTS 25 Challenge",
    organizer: "Brooks Running",
    date: "2025-11-01",
    endDate: "2025-11-30",
    location: { 
      city: "Virtual", 
      venue: "Anywhere", 
      distance: 0,
      state: "Virtual"
    },
    type: "challenge",
    distance: { value: 25, unit: "mi" },
    registrationUrl: "https://www.strava.com/challenges/brooks-adrenaline-gts-25",
    image: "https://images.unsplash.com/photo-1552674605-db6ffd4facb5?w=800",
    price: { early: 0, regular: 0, late: 0 },
    recommendationReason: "Celebrate the Adrenaline GTS 25",
    socialProof: {
      followingCount: 31,
      totalInterested: 512
    },
    saved: false,
    tags: ["Virtual", "Distance Goal"],
    isBrandChallenge: true,
    brand: "Brooks Running",
    rewards: ["Digital badge", "Exclusive discount", "Early access to GTS 25"]
  },
  {
    id: "challenge_3",
    name: "November 5K x Brooks Challenge",
    organizer: "Brooks Running",
    date: "2025-11-01",
    endDate: "2025-11-30",
    location: { 
      city: "Virtual", 
      venue: "Anywhere", 
      distance: 0,
      state: "Virtual"
    },
    type: "challenge",
    distance: { value: 5, unit: "km" },
    registrationUrl: "https://www.strava.com/challenges/brooks-november-5k",
    image: "https://images.unsplash.com/photo-1513593771513-7b58b6c4af38?w=800",
    price: { early: 0, regular: 0, late: 0 },
    recommendationReason: "Quick goal to stay active",
    socialProof: {
      followingCount: 18,
      totalInterested: 248
    },
    saved: false,
    tags: ["Virtual", "5K Goal"],
    isBrandChallenge: true,
    brand: "Brooks Running",
    rewards: ["Digital badge", "15% off discount", "Weekly motivation emails"]
  },
  {
    id: "event_7",
    name: "Silicon Valley Half Marathon",
    organizer: "Run Toto Run Events",
    date: "2025-10-12",
    location: { 
      city: "San Jose", 
      venue: "Downtown San Jose", 
      distance: 45.2,
      state: "CA"
    },
    type: "road_race",
    distance: { value: 13.1, unit: "mi" },
    registrationUrl: "https://www.svhalfmarathon.com",
    image: "https://images.unsplash.com/photo-1532444458054-01a7dd3e9fca?w=800",
    price: { early: 85, regular: 105, late: 125 },
    recommendationReason: "Matches your training pace",
    socialProof: {
      followingCount: 9,
      totalInterested: 334
    },
    saved: false,
    tags: ["Half Marathon", "Fast Course"]
  }
];

export const mockActivity = {
  id: "activity_456",
  name: "Morning Run",
  date: "2025-01-15",
  time: "06:30 AM",
  type: "Run",
  distance: 10.2,
  duration: "1:22:34",
  pace: "8:05/mi",
  calories: 650,
  elevation: 215,
  splits: [
    { mile: 1, pace: "8:12", elevation: 15 },
    { mile: 2, pace: "8:05", elevation: 25 },
    { mile: 3, pace: "7:58", elevation: 30 },
    { mile: 4, pace: "8:10", elevation: 20 },
    { mile: 5, pace: "8:03", elevation: 35 },
    { mile: 6, pace: "7:59", elevation: 25 },
    { mile: 7, pace: "8:08", elevation: 20 },
    { mile: 8, pace: "8:02", elevation: 15 },
    { mile: 9, pace: "7:55", elevation: 10 },
    { mile: 10, pace: "7:50", elevation: 20 }
  ]
};

export const mockNotifications = [
  {
    id: "notif_1",
    type: "post_activity",
    title: "Ready for your next challenge?",
    message: "Great run! You might enjoy the Bay to Breakers 12K in 8 weeks",
    event: mockEvents[0],
    timestamp: "2 hours ago",
    read: false
  },
  {
    id: "notif_2",
    type: "milestone",
    title: "New PR Alert! 🎉",
    message: "You just hit a new 10K PR—ready for a race in a few months?",
    suggestedEvents: [mockEvents[0], mockEvents[6]],
    timestamp: "1 day ago",
    read: false
  },
  {
    id: "notif_3",
    type: "early_bird",
    title: "Early Bird Registration",
    message: "Registration opens soon for Big Sur Marathon",
    event: mockEvents[1],
    timestamp: "3 days ago",
    read: true
  },
  {
    id: "notif_4",
    type: "last_call",
    title: "Last Call!",
    message: "Only 2 weeks until Bay to Breakers 12K",
    event: mockEvents[0],
    timestamp: "1 week ago",
    read: true
  },
  {
    id: "notif_5",
    type: "challenge_completion",
    title: "Challenge Complete! 🏆",
    message: "You crushed the Fall Running Challenge. Check out similar events",
    suggestedEvents: [mockEvents[6], mockEvents[7]],
    timestamp: "2 weeks ago",
    read: true
  },
  {
    id: "notif_6",
    type: "weekly_digest",
    title: "3 new events match your interests",
    message: "December 10K x Brooks Challenge, Mount Tam Trail Half, and more",
    events: [mockEvents[6], mockEvents[3], mockEvents[8]],
    timestamp: "1 week ago",
    read: false
  }
];

