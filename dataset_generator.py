import pandas as pd
import random
import os

def generate_review_dataset(output_file="sample_reviews.csv", num_samples=600):
    """
    Generates realistic review data for Telangana Engineering Colleges
    across Positive, Negative, and Neutral classes.
    """

    positive_templates = [
        "The faculty members at {college} are exceptionally supportive, qualified, and always encourage research projects.",
        "Placements have been outstanding this academic year with top tier IT and core companies visiting the campus.",
        "Infrastructure is state of the art with well equipped computer labs, high speed Wi-Fi, and a vast digital library.",
        "Campus life is vibrant with regular cultural fests, technical symposiums, and sports competitions organized every semester.",
        "Great academic environment and excellent encouragement for student startups and innovation projects.",
        "The placement cell conducts rigorous training sessions on coding, aptitude, and soft skills from 3rd year onwards.",
        "Hostel facilities are clean, hygienic food is served in the mess, and strict safety measures are in place.",
        "Faculty members explain complex concepts clearly with practical demonstrations and real world case studies.",
        "Laboratories have modern instruments and hardware setups required for hands-on learning.",
        "Transportation facilities cover almost all major routes across Hyderabad and Secunderabad efficiently.",
        "The college encourages active participation in hackathons, project expos, and national level technical contests.",
        "Library has an extensive collection of reference books, international journals, and quiet reading halls.",
        "Friendly management, helpful teaching staff, and great peer learning opportunities.",
        "Placements in CSE and ECE branches are top notch with competitive salary packages offered.",
        "Overall highly recommended institution for students aiming for strong technical foundation and career growth."
    ]

    neutral_templates = [
        "Infrastructure is decent but the laboratories require modernization and upgraded equipment.",
        "Faculty members are experienced, though some departments lack proper guest lectures and industrial exposure.",
        "Placements are average with mostly mass recruiters visiting campus. Higher packages depend on personal effort.",
        "Hostel facilities need minor improvements and Wi-Fi connectivity is occasionally slow in peak hours.",
        "Campus life is balanced with moderate focus on both academics and extracurricular activities.",
        "College rules are somewhat strict regarding attendance and dress code, but overall environment is decent.",
        "Transportation fees are slightly high compared to public transport options available nearby.",
        "Library has adequate books for syllabus, though adding more latest domain books would be beneficial.",
        "Canteen food quality is moderate with reasonable prices, though seating capacity can be expanded.",
        "Sports facilities exist for cricket and volleyball, but indoor sports complex needs better maintenance.",
        "The curriculum is aligned with university guidelines, though more industry-ready practical modules could be added.",
        "Management is approachable for academic grievances, though administrative approvals can take time."
    ]

    negative_templates = [
        "Faculty in certain departments lack teaching skills and rely purely on outdated textbook slides.",
        "Placements are below expectations with very few core engineering companies visiting the campus.",
        "Infrastructure is poorly maintained, computer systems in labs are outdated, and Wi-Fi rarely works.",
        "Hostel food quality is substandard and basic amenities like clean drinking water and hot water are frequently missing.",
        "Strict rules and extreme pressure regarding attendance without focus on actual conceptual understanding.",
        "Lack of encouragement for sports, cultural activities, or technical clubs on campus.",
        "High tuition and transportation fees with disappointing facilities provided in return.",
        "Administrative response to student complaints is sluggish and unhelpful.",
        "Library lacks sufficient copies of core subject reference books during examination time.",
        "Laboratory instruments are frequently non-functional or broken during practical examination sessions.",
        "Canteen hygiene is poor and limited food choices are offered to students.",
        "Overall not recommended unless you are willing to prepare for off-campus placements completely on your own."
    ]

    colleges = [
        "CBIT", "Vasavi College of Engineering", "VNR VJIET", "GRIET", "MGIT",
        "CVR College of Engineering", "Sreenidhi Institute of Science and Technology",
        "Anurag University", "Institute of Aeronautical Engineering", "BVRIT",
        "MLR Institute of Technology", "Geethanjali College of Engineering and Technology",
        "MVSR Engineering College", "ACE Engineering College", "VBIT", "KPRIT",
        "CMR Engineering College", "GNITS", "JNTUH UCE", "Stanley College of Engineering"
    ]

    data = []

    for _ in range(num_samples // 3):
        # Positive sample
        col = random.choice(colleges)
        text = random.choice(positive_templates).format(college=col)
        # Add slight natural variations
        if random.random() > 0.5:
            text += " " + random.choice(positive_templates).format(college=col)
        data.append({"text": text, "label": "Positive", "rating": random.randint(4, 5)})

        # Neutral sample
        col = random.choice(colleges)
        text = random.choice(neutral_templates).format(college=col)
        if random.random() > 0.5:
            text += " " + random.choice(neutral_templates).format(college=col)
        data.append({"text": text, "label": "Neutral", "rating": 3})

        # Negative sample
        col = random.choice(colleges)
        text = random.choice(negative_templates).format(college=col)
        if random.random() > 0.5:
            text += " " + random.choice(negative_templates).format(college=col)
        data.append({"text": text, "label": "Negative", "rating": random.randint(1, 2)})

    df = pd.DataFrame(data)
    df.to_csv(output_file, index=False)
    print(f"Generated {len(df)} sample reviews and saved to {output_file}")
    return df

if __name__ == "__main__":
    generate_review_dataset()
