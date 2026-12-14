// Runs once, when MongoDB starts with an EMPTY data volume (database "campus").
// It creates the students collection with a validation rule and a few documents.

db.createCollection("students", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["name", "branch"],
      properties: {
        name: { bsonType: "string", minLength: 1 },
        email: { bsonType: "string" },
        branch: { bsonType: "string" },
        year: { bsonType: "number", minimum: 1, maximum: 5 },
        skills: { bsonType: "array", items: { bsonType: "string" } },
        projects: {
          bsonType: "array",
          items: {
            bsonType: "object",
            required: ["name", "status"],
            properties: {
              name: { bsonType: "string" },
              status: { enum: ["Planned", "In Progress", "Completed"] },
            },
          },
        },
      },
    },
  },
});

db.students.createIndex({ email: 1 }, { unique: true, sparse: true });

db.students.insertMany([
  {
    name: "Alice",
    email: "alice@campus.example",
    branch: "CSE",
    year: 3,
    skills: ["Python", "C++"],
    projects: [{ name: "Search Engine", status: "Completed" }],
  },
  {
    name: "Asha Rao",
    email: "asha.rao@campus.example",
    branch: "CSE",
    year: 2,
    skills: ["Python", "PostgreSQL", "Docker"],
    projects: [
      { name: "Campus Navigator", status: "In Progress" },
      { name: "Mess Menu Predictor", status: "Planned" },
    ],
  },
  {
    name: "Ben Thomas",
    email: "ben.thomas@campus.example",
    branch: "ECE",
    year: 3,
    skills: ["C", "Embedded C", "Rust"],
    projects: [{ name: "Smart Attendance Reader", status: "Completed" }],
  },
  {
    name: "Chen Wei",
    email: "chen.wei@campus.example",
    branch: "CSE",
    year: 4,
    skills: ["Kotlin", "Android"],
    projects: [],
  },
  {
    name: "Divya Menon",
    email: "divya.menon@campus.example",
    branch: "Mathematics",
    year: 1,
    skills: ["Python", "PyTorch"],
    projects: [{ name: "Handwriting Recognizer", status: "In Progress" }],
    mentor: { name: "Dr. K. Iyer", department: "Mathematics" },
  },
]);

print("CampusDB: MongoDB playground data created.");
