import os
from googleapiclient.discovery import build
import random

# Try to load .env file if it exists
try:
    from dotenv import load_dotenv
    import pathlib
    env_path = pathlib.Path(__file__).parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
except Exception:
    pass  # Silently fail if dotenv not available or .env doesn't exist

# Note: Set YOUTUBE_API_KEY environment variable before running if you want real YouTube results

# Multi-Language Emotion to Music Query Mapping (Updated with 2024-2025 releases)
EMOTION_MUSIC_MAPPING = {
    'english': {
        'angry': [
            'calm piano music 2024', 'meditation music latest', 'peaceful instrumental',
            'relaxing classical music', 'spa music relaxation', 'nature sounds meditation',
            'deep breathing music', 'stress relief music', 'zen meditation 2024',
            'peaceful guitar instrumental', 'calming ocean waves', 'tranquil forest sounds',
            'yoga relaxation music', 'mindfulness meditation', 'soothing rain sounds'
        ],
        'disgust': [
            'upbeat pop 2024', 'feel good songs 2024', 'happy vibes playlist',
            'energetic dance music', 'positive energy songs', 'uplifting pop hits',
            'Bruno Mars greatest hits', 'Dua Lipa dance songs', 'The Weeknd popular songs',
            'Ed Sheeran feel good', 'Taylor Swift upbeat', 'Ariana Grande energetic',
            'Doja Cat fun songs', 'Lizzo confidence anthems', 'Pharrell Williams Happy'
        ],
        'fear': [
            'calming music 2024', 'lofi hip hop 2024', 'reassuring ambient music',
            'peaceful sleep music', 'anxiety relief music', 'comfort songs playlist',
            'gentle acoustic guitar', 'soft piano melodies', 'warm jazz instrumental',
            'cozy coffee shop music', 'safe space ambient', 'healing frequency music',
            'therapeutic soundscapes', 'grounding meditation', 'peaceful night music'
        ],
        'happy': [
            'Happy Pharrell Williams', 'Can\'t Stop the Feeling Justin Timberlake', 'Levitating Dua Lipa',
            'Shake It Off Taylor Swift', 'Good Time Owl City Carly Rae Jepsen', 'Uptown Funk Bruno Mars',
            'Best Day of My Life American Authors', 'Sugar Maroon 5', 'Blinding Lights The Weeknd',
            'Cheap Thrills Sia', 'top hits 2024', 'trending pop songs 2024',
            'party music playlist', 'celebration songs', 'summer vibes 2024'
        ],
        'sad': [
            'Fix You Coldplay', 'Let Her Go Passenger', 'Someone Like You Adele',
            'All I Want Kodaline', 'Skinny Love Birdy', 'The Night We Met Lord Huron',
            'I Will Always Love You Whitney Houston', 'Say You Won\'t Let Go James Arthur',
            'Love In The Dark Adele', 'When the Party\'s Over Billie Eilish',
            'Stay With Me Sam Smith', 'Jealous Labrinth', 'This Town Niall Horan',
            'Perfect Ed Sheeran', 'Memories Maroon 5', 'Photograph Ed Sheeran',
            'Lose You to Love Me Selena Gomez', 'Happier Ed Sheeran', 'Too Good at Goodbyes Sam Smith',
            'Unsteady X Ambassadors', 'The Scientist Coldplay', 'Let It Go James Bay',
            'You Are The Reason Calum Scott', 'Hurt Christina Aguilera', 'Forever Young Alphaville',
            'Drivers License Olivia Rodrigo'
        ],
        'surprise': [
            'viral hits 2024', 'trending music 2024', 'new releases 2024',
            'TikTok viral songs', 'unexpected music discoveries', 'genre fusion hits',
            'breakthrough artists 2024', 'chart toppers this week', 'music awards 2024',
            'Grammy winners 2024', 'Billboard Hot 100', 'Spotify viral global',
            'emerging artists playlist', 'indie breakthrough hits', 'unexpected collaborations'
        ],
        'neutral': [
            'lofi beats 2024', 'chill music 2024', 'acoustic playlist 2024',
            'study music focus', 'background instrumental', 'coffee shop ambience',
            'smooth jazz playlist', 'indie folk acoustic', 'mellow vibes music',
            'relaxed evening playlist', 'sunset chill songs', 'lazy sunday music',
            'work from home playlist', 'reading music background', 'rainy day acoustic'
        ]
    },
    'kannada': {
        'angry': [
            'kannada peaceful songs 2024', 'kannada meditation music', 'kannada calm songs',
            'kannada instrumental music', 'kannada flute music', 'kannada devotional peaceful',
            'kannada classical instrumental', 'kannada nature sounds', 'kannada yoga music',
            'Hamsalekha peaceful melodies', 'Ilaiyaraaja kannada calm', 'kannada spa music'
        ],
        'disgust': [
            'kannada mass songs 2024', 'UI movie songs', 'Bagheera songs',
            'KGF mass bgm', 'Salaga mass songs', 'Roberrt power songs',
            'Yash mass songs', 'Sudeep energetic songs', 'Darshan mass hits',
            'Upendra stylish songs', 'Shiva Rajkumar punch songs', 'Puneeth Rajkumar energetic',
            'Kantara Varaha Roopam', 'Vikrant Rona theme', 'James kannada mass'
        ],
        'fear': [
            'kannada devotional songs 2024', 'kannada soothing music', 'kannada calm melodies',
            'Hanuman Chalisa kannada', 'Vishnu Sahasranama kannada', 'kannada bhajans peaceful',
            'Ganesha songs kannada', 'Shiva stotram kannada', 'kannada temple music',
            'Ayyappa songs kannada', 'Lakshmi aarti kannada', 'kannada morning prayers'
        ],
        'happy': [
            'Ondu Malebillu Chakravarthy', 'Belageddu Kirik Party', 'Thamnam Thamnam Mr Mrs Ramachari',
            'Jai Sriram Tagaru', 'Gesture Song Badava Rascal', 'Yenammi Yenammi Ayogya',
            'Mental Manja Auto', 'Kudi Notto Bachelor Party', 'Bombe Helutaite Rajkumar Reprise',
            'Ninna Snehakade Lucky Man', 'Googly songs', 'Mungaru Male songs',
            'Raajakumara happy songs', 'Kirik Party songs', 'Masterpiece dance numbers'
        ],
        'sad': [
            'Ninna Snehake Milana', 'Anisuthide Yaako Indu Mungaru Male', 'Onde Usiranthe Milana',
            'Araluthiru Jeevada Geleya Mungaru Male', 'Beladingalaagi Baa Mugura Male 2',
            'Male Nintu Hoda Mele Milana', 'Araluva Hoovugale America America',
            'Neenena Mareyada Murali Meets Meera', 'Baanige Hoovu Beelaga Amrutha Ghalige',
            'Gaganave Baagi Chitra', 'Usire Usire Hebbuli', 'Ninna Neenu Plus',
            'Yaarige Yaaruntu America America', 'Yaava Mohana Murali Kareyitu America America',
            'Baare Baare Premalokaa', 'Nagu Endhidhe Pallavi Anupallavi',
            'Madhura Pisumaatige Shruthi', 'Ee Bhoomi Bannada Buguri Kasturi Nivasa',
            'Nee Bandu Nintaaga Kasturi Nivasa', 'Jeeva Veene Eradu Kanasu',
            'Naguva Nayana Pallavi Anupallavi', 'Ee Sanje Yakagide Geleya',
            'Kanasallu Neene Aramane', 'Kanna Haniyondige RangiTaranga',
            'Nadedu Banda Dari Naa Ninna Mareyalare', 'Anuraagada Kaadina Prathama Ushakirana'
        ],
        'surprise': [
            'kannada new songs 2024', 'Max kannada movie songs', 'kannada trending songs',
            'Kantara viral songs', 'KGF trending music', '777 Charlie songs',
            'Vikrant Rona music', 'Garuda Gamana Vrishabha', 'Sapta Sagaradaache Ello',
            'Kavaludaari songs', 'Dia kannada songs', 'Avane Srimannarayana music',
            'Kotigobba 3 songs', 'Bhajarangi 2 music', 'Roberrt latest songs'
        ],
        'neutral': [
            'kannada melody songs 2024', 'Yuva Rajkumar songs', 'kannada soft songs',
            'Hamsalekha melodies', 'Ilaiyaraaja kannada hits', 'Mano Murthy songs',
            'V Harikrishna melodies', 'Arjun Janya soft songs', 'Ravi Basrur melodies',
            'Charan Raj music', 'Ajaneesh Loknath songs', 'B Ajaneesh Loknath melodies',
            'Vasuki Vaibhav songs', 'Judah Sandhy music', 'Midhun Mukundan kannada'
        ]
    },
    'telugu': {
        'angry': [
            'telugu peaceful songs 2024', 'telugu meditation music', 'telugu calm songs',
            'telugu instrumental music', 'telugu flute melodies', 'telugu devotional calm',
            'telugu classical peaceful', 'telugu nature sounds', 'telugu relaxation music',
            'Ilaiyaraaja telugu calm', 'AR Rahman telugu peaceful', 'MM Keeravani melodies'
        ],
        'disgust': [
            'telugu mass songs 2024', 'Devara songs', 'Game Changer songs',
            'RRR Naatu Naatu', 'Pushpa Srivalli', 'Ala Vaikunthapurramuloo mass',
            'Baahubali mass bgm', 'Sarileru Neekevvaru power', 'Akhanda mass songs',
            'Mahesh Babu mass hits', 'Prabhas powerful songs', 'Allu Arjun stylish songs',
            'NTR energetic songs', 'Ram Charan mass hits', 'Ravi Teja punch songs',
            'Salaar telugu mass', 'HanuMan theme music', 'Tillu Square mass'
        ],
        'fear': [
            'telugu devotional songs 2024', 'telugu soothing music', 'telugu calm melodies',
            'Venkateswara Suprabhatam', 'Hanuman Chalisa telugu', 'Vishnu Sahasranamam',
            'Ayyappa Swamy songs', 'Shiva Panchakshari', 'Ganesh songs telugu',
            'Lakshmi stotram telugu', 'Durga Devi songs', 'Saraswati Vandana telugu',
            'SPB devotional telugu', 'MS Subbulakshmi telugu', 'Nityasree Mahadevan'
        ],
        'happy': [
            'Butta Bomma Ala Vaikunthapuramlo', 'DJ Tillu Title Song', 'Ramulo Ramula Ala Vaikunthapuramlo',
            'Dhaari Choodu Krack', 'Daang Daang Sarileru Neekevvaru', 'Naatu Naatu RRR',
            'Jai Balayya Akhanda', 'Arere Vaanaa Suryakantham', 'Mind Block Sarileru Neekevvaru',
            'Ma Ma Mahesha Sarkaru Vaari Paata', 'Pushpa 2 songs', 'telugu dance songs 2024',
            'Fidaa happy songs', 'Geetha Govindam romantic', 'Uppena love songs'
        ],
        'sad': [
            'Inthakante Bathike Sita Ramam', 'Kanureppala Kaalam Vedam',
            'Em Sandeham Ledu Oohalu Gusagusalade', 'Samajavaragamana Melody Ala Vaikunthapuramulo',
            'Ninnu Kori Gharshana', 'Tharagani Baruvaina Dear Comrade',
            'Priyathama Neevachata Kusalama Jalsa', 'Gunde Jaari Gallanthayyinde Ishq',
            'O Priya Priya Geethanjali', 'Ye Hrudayam Malli Raava',
            'Undipova Nuvvila Savaari', 'Kaadhile Kaadhalu Jersey',
            'Yamini Bro', 'Oh My Friend Oh My Friend', 'Kanavadaina Love Story',
            'Neeli Neeli Aakasam 30 Rojullo Preminchadam Ela', 'Kadalalle Dear Comrade',
            'Manohara Sita Ramam', 'Eppudo Ninnu Kanche', 'Adiga Adiga Ninnu Kori',
            'Vachindamma Geetha Govindam', 'Ninnila Tholi Prema', 'Tharagathi Gadhi Colour Photo',
            'Idhi Katha Kaadhu V', 'Nuvve Nuvve Khadgam', 'Mellaga Tellarindoi Sita Ramam'
        ],
        'surprise': [
            'telugu new songs 2024', 'Salaar songs', 'telugu trending songs 2024',
            'RRR Oscar winning song', 'Pushpa viral songs', 'HanuMan trending music',
            'Tillu Square viral hits', 'Eagle trending songs', 'Extra Ordinary Man music',
            'Guntur Kaaram latest', 'Saindhav songs', 'Naa Saami Ranga music',
            'Bhagavanth Kesari hits', 'Tiger Nageswara Rao', 'Adipurush telugu songs'
        ],
        'neutral': [
            'telugu melody songs 2024', 'Guntur Kaaram songs', 'telugu soft songs',
            'Ilaiyaraaja telugu melodies', 'AR Rahman telugu hits', 'MM Keeravani songs',
            'Devi Sri Prasad melodies', 'Thaman soft songs', 'Anirudh telugu melodies',
            'GV Prakash telugu songs', 'Sai Karthik melodies', 'Mickey J Meyer songs',
            'Gopi Sundar telugu hits', 'Sid Sriram melodies', 'Hesham Abdul Wahab telugu'
        ]
    },
    'tamil': {
        'angry': [
            'tamil peaceful songs 2024', 'tamil meditation music', 'tamil calm songs',
            'tamil instrumental music', 'tamil flute melodies', 'tamil devotional peaceful',
            'tamil classical calm', 'tamil nature sounds', 'tamil relaxation music',
            'Ilaiyaraaja peaceful tamil', 'AR Rahman calm melodies', 'Yuvan calm songs'
        ],
        'disgust': [
            'tamil mass songs 2024', 'Leo songs', 'Jailer songs',
            'Vikram mass bgm', 'Beast mass songs', 'Varisu power songs',
            'Thunivu energetic songs', 'Ponniyin Selvan mass', 'Valimai mass bgm',
            'Vijay mass songs', 'Ajith powerful songs', 'Rajinikanth stylish songs',
            'Suriya energetic hits', 'Vikram mass numbers', 'Dhanush punch songs',
            'Jawan tamil mass', 'Viduthalai mass songs', 'Maaveeran energetic'
        ],
        'fear': [
            'tamil devotional songs 2024', 'tamil soothing music', 'tamil calm melodies',
            'Murugan songs tamil', 'Vinayagar songs', 'Vishnu Sahasranamam tamil',
            'Hanuman Chalisa tamil', 'Shiva Panchaksharam', 'Lakshmi aarti tamil',
            'Ayyappan songs tamil', 'Amman devotional', 'Perumal songs tamil',
            'TMS devotional tamil', 'Veeramani Raju bhajans', 'Nithyasree devotional'
        ],
        'happy': [
            'Arabic Kuthu Beast', 'Vaathi Coming Master', 'Jimikki Kammal Velipadinte Pusthakam',
            'Chellamma Doctor', 'Private Party Don', 'Why This Kolaveri Di 3',
            'Jolly O Gymkhana Beast', 'So Baby Doctor', 'Kadhal Psycho Saaho Tamil',
            'Thalapathy Vijay Kutty Story Master', 'Vettaiyan songs', 'tamil dance songs 2024',
            '96 movie songs', 'Mersal happy songs', 'Bigil dance numbers'
        ],
        'sad': [
            'Munbe Vaa Sillunu Oru Kadhal', 'Enna Solla Pogirai Kandukondein Kandukondein',
            'Ondraga Yennai Arindhaal', 'Innum Konjam Maryan', 'Yenna Solla Thanga Meengal',
            'Neela Nilave RDX', 'Vaseegara Minnale', 'Kaadhal Sadugudu Alaipayuthey',
            'Aarariraro Raam', 'Unakkenna Venum Sollu Yennai Arindhaal',
            'Mazhai Kuruvi Chekka Chivantha Vaanam', 'Nallai Allai Kaatru Veliyidai',
            'Senthoora Bogan', 'Thalli Pogathey Achcham Yenbadhu Madamaiyada',
            'Kannana Kanne Viswasam', 'Idhu Varai Goa', 'New York Nagaram Sillunu Oru Kadhal',
            'Kadhal Rojave Roja', 'Vellai Pookal Kannathil Muthamittal', 'Uyire Bombay',
            'Pookkale Sattru I', 'Oh Penne Vanakkam Chennai', 'Yedho Ondru Paiyaa',
            'Anbe En Anbe Dhaam Dhoom', 'Nee Paartha Vizhigal 3', 'Ennodu Nee Irundhaal I'
        ],
        'surprise': [
            'tamil new songs 2024', 'Indian 2 songs', 'tamil trending songs 2024',
            'Jailer viral songs', 'Leo trending music', 'Jawan tamil viral',
            'Ponniyin Selvan trending', 'Vikram viral hits', 'Varisu trending songs',
            'Thunivu viral music', 'Captain Miller songs', 'Ayalaan music',
            'Aranmanai 4 songs', 'Merry Christmas tamil', 'Mark Antony music'
        ],
        'neutral': [
            'tamil melody songs 2024', 'Maharaja songs', 'tamil soft songs',
            'Ilaiyaraaja melodies', 'AR Rahman soft hits', 'Yuvan Shankar Raja melodies',
            'Anirudh soft songs', 'GV Prakash melodies', 'Harris Jayaraj soft hits',
            'Imman melodies', 'Santhosh Narayanan soft', 'Dhibu Ninan Thomas songs',
            'Govind Vasantha melodies', 'Santhosh Dhayanidhi soft', 'Sean Roldan melodies'
        ]
    },
    'hindi': {
        'angry': [
            'hindi peaceful songs 2024', 'hindi meditation music', 'hindi calm songs',
            'hindi instrumental music', 'hindi flute melodies', 'hindi devotional peaceful',
            'hindi classical calm', 'hindi nature sounds', 'hindi relaxation music',
            'AR Rahman peaceful hindi', 'Pritam calm melodies', 'Amit Trivedi soft songs'
        ],
        'disgust': [
            'hindi mass songs 2024', 'Pathaan songs', 'Jawan songs',
            'Tiger 3 mass bgm', 'Animal mass songs', 'Dunki power songs',
            'Fighter energetic songs', 'Salaar hindi mass', 'Bade Miyan Chote Miyan',
            'Shah Rukh Khan mass hits', 'Salman Khan powerful songs', 'Hrithik Roshan stylish songs',
            'Ranbir Kapoor energetic', 'Ranveer Singh mass hits', 'Tiger Shroff action songs'
        ],
        'fear': [
            'hindi devotional songs 2024', 'hindi soothing music', 'hindi calm melodies',
            'Hanuman Chalisa', 'Vishnu Sahasranamam hindi', 'Shiva Tandava Stotram',
            'Ganesh Aarti', 'Durga Chalisa', 'Krishna Bhajans',
            'Sai Baba Aarti', 'Lakshmi Aarti', 'hindi morning prayers',
            'Jagjit Singh devotional', 'Anuradha Paudwal bhajans', 'Lata Mangeshkar devotional'
        ],
        'happy': [
            'Gallan Goodiyan Dil Dhadakne Do', 'Badtameez Dil Yeh Jawaani Hai Deewani', 'Dil Dhadakne Do Zindagi Na Milegi Dobara',
            'Ilahi Yeh Jawaani Hai Deewani', 'Morni Banke Badhaai Do', 'Kar Gayi Chull Kapoor Sons',
            'Nachde Ne Saare Baar Baar Dekho', 'London Thumakda Queen', 'Aankh Marey Simmba',
            'Kala Chashma Baar Baar Dekho', 'hindi dance songs 2024', 'Bollywood party songs',
            'Desi celebration songs', 'Wedding dance hits', 'Bollywood trending 2024'
        ],
        'sad': [
            'Tum Hi Ho Aashiqui 2', 'Channa Mereya Ae Dil Hai Mushkil', 'Kabira Yeh Jawaani Hai Deewani',
            'Agar Tum Saath Ho Tamasha', 'Ae Dil Hai Mushkil', 'Tujhe Kitna Chahne Lage Kabir Singh',
            'Pal Jalebi', 'Phir Bhi Tumko Chaahunga Half Girlfriend', 'Bekhayali Kabir Singh',
            'Tere Bin Simmba', 'Hawayein Jab Harry Met Sejal', 'Tera Ban Jaunga Kabir Singh',
            'Pachtaoge Jaani', 'Kalank Title Track', 'Shayad Love Aaj Kal',
            'Dil Diyan Gallan Tiger Zinda Hai', 'Tere Sang Yaara Rustom', 'Bolna Kapoor Sons',
            'Raabta Agent Vinod', 'Muskurane Ki Wajah Tum Ho CityLights', 'Samjhawan Humpty Sharma Ki Dulhania'
        ],
        'surprise': [
            'hindi new songs 2024', 'Bollywood trending songs 2024', 'hindi viral hits',
            'Animal viral songs', 'Pathaan trending music', 'Jawan viral hits',
            'Dunki trending songs', 'Fighter viral music', 'Bollywood chartbusters 2024',
            'T-Series trending', 'Zee Music viral hits', 'Sony Music trending'
        ],
        'neutral': [
            'hindi melody songs 2024', 'Bollywood soft songs', 'hindi romantic melodies',
            'AR Rahman melodies', 'Pritam soft songs', 'Arijit Singh melodies',
            'Atif Aslam soft hits', 'Shreya Ghoshal melodies', 'Sonu Nigam soft songs',
            'Amit Trivedi melodies', 'Vishal-Shekhar soft hits', 'Sachin-Jigar melodies',
            'Anirudh hindi songs', 'Tanishk Bagchi melodies', 'Rochak Kohli soft songs'
        ]
    }
}

class MusicRecommender:
    def __init__(self):
        self.api_key = os.getenv('YOUTUBE_API_KEY')
        if not self.api_key:
            print("WARNING: YOUTUBE_API_KEY not found in environment variables.")
            self.youtube = None
        else:
            self.youtube = build('youtube', 'v3', developerKey=self.api_key)

    def get_recommendations(self, emotion, language='english'):
        """
        Returns a list of video details based on the detected emotion and language.
        
        Args:
            emotion: Detected emotion (happy, sad, angry, etc.)
            language: Language for music recommendations (english, kannada, telugu, tamil)
        """
        if not emotion:
            return []
        
        # Validate language
        if language not in EMOTION_MUSIC_MAPPING:
            language = 'english'  # Default to English if invalid language
        
        # Get a random query for the emotion and language to add variety
        queries = EMOTION_MUSIC_MAPPING.get(language, {}).get(emotion, ['popular music'])
        query = random.choice(queries)
        
        if not self.youtube:
            # Return dummy data if no API key is present (for testing/demo)
            return self._get_dummy_data(emotion, query, language)

        try:
            # First, search for videos with music-related query
            request = self.youtube.search().list(
                part="snippet",
                maxResults=10,
                q=query + " official music video",
                type="video",
                videoCategoryId="10",  # Category 10 = Music
                videoDuration="medium"  # Exclude shorts
            )
            response = request.execute()
            
            videos = []
            for item in response['items']:
                video = {
                    'title': item['snippet']['title'],
                    'thumbnail': item['snippet']['thumbnails']['high']['url'],
                    'videoId': item['id']['videoId'],
                    'channel': item['snippet']['channelTitle']
                }
                videos.append(video)
                
                # Stop once we have 5 videos
                if len(videos) >= 5:
                    break
            
            # If no videos found, return dummy data
            if not videos:
                print("No videos found from YouTube API, returning dummy data")
                return self._get_dummy_data(emotion, query, language)
                    
            return videos

        except Exception as e:
            print(f"Error fetching from YouTube API: {e}")
            # Return dummy data instead of empty list
            return self._get_dummy_data(emotion, query, language)

    def _get_dummy_data(self, emotion, query, language):
        """Fallback data when API key is missing - shows language-specific demo songs"""
        # Language-specific song examples
        song_examples = {
            'english': ['Song 1', 'Song 2', 'Song 3', 'Song 4', 'Song 5'],
            'kannada': ['ಹಾಡು 1', 'ಹಾಡು 2', 'ಹಾಡು 3', 'ಹಾಡು 4', 'ಹಾಡು 5'],
            'telugu': ['పాట 1', 'పాట 2', 'పాట 3', 'పాట 4', 'పాట 5'],
            'tamil': ['பாடல் 1', 'பாடல் 2', 'பாடல் 3', 'பாடல் 4', 'பாடல் 5'],
            'hindi': ['गाना 1', 'गाना 2', 'गाना 3', 'गाना 4', 'गाना 5']
        }
        
        songs = song_examples.get(language, song_examples['english'])
        
        return [
            {
                'title': f"{songs[i]} - {language.title()} {emotion.title()} Music ({query})",
                'thumbnail': f"https://via.placeholder.com/480x360.png?text={language.title()}+Song+{i+1}",
                'videoId': f"demo_{language}_{i}",
                'channel': f"{language.title()} Music Channel"
            }
            for i in range(5)
        ]
