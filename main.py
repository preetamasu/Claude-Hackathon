import streamlit as st
from anthropic import Anthropic
import requests
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ===== FUNCTIONS =====

def get_eth_price():
    """Get current ETH price from CoinGecko"""
    try:
        response = requests.get(
            "https://api.coingecko.com/api/v3/simple/price?ids=ethereum&vs_currencies=usd",
            timeout=5
        )
        data = response.json()
        return data["ethereum"]["usd"]
    except:
        return None

def get_etherfi_tvl():
    """Get EtherFi TVL from DefiLlama"""
    try:
        response = requests.get(
            "https://api.llama.fi/protocol/ether.fi",
            timeout=5
        )
        data = response.json()
        
        # Get TVL - it might be in different places depending on API response
        tvl = data.get("tvl")
        
        # If tvl is a list, get the most recent value
        if isinstance(tvl, list) and len(tvl) > 0:
            tvl = tvl[-1]
        
        # If tvl is still not a number, use default
        if not isinstance(tvl, (int, float)):
            tvl = 8000000000
            
        return tvl
    except Exception as e:
        # Fallback to $8B if API fails
        return 8000000000

# ===== PAGE SETUP =====

st.set_page_config(
    page_title="Eli the EtherFi Tutor", 
    page_icon="💡",
    layout="centered"
)

st.title("💡 Eli the Ether.fi Tutor")
st.caption("Your AI-powered guide to understanding EtherFi and DeFi!")

# Get API key from environment variable
api_key = os.getenv("ANTHROPIC_API_KEY")

if not api_key:
    st.error("⚠️ ANTHROPIC_API_KEY not found!")
    st.info("""
    **To fix this:**
    1. Create a file called `.env` in your project folder
    2. Add this line: `ANTHROPIC_API_KEY=your-key-here`
    3. Save the file
    4. Restart the app
    
    **Example .env file:**
    ```
    ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxx
    ```
    """)
    st.stop()

# Initialize Claude client
try:
    client = Anthropic(api_key=api_key)
except Exception as e:
    st.error(f"⚠️ Error initializing Claude: {str(e)}")
    st.stop()

# ===== SHOW LIVE DATA =====

col1, col2 = st.columns(2)

with col1:
    eth_price = get_eth_price()
    if eth_price:
        st.metric("💰 Current ETH Price", f"${eth_price:,.2f}")
    else:
        st.metric("💰 Current ETH Price", "Loading...")

with col2:
    tvl = get_etherfi_tvl()
    # Make sure tvl is a number before dividing
    if isinstance(tvl, (int, float)):
        tvl_billions = tvl / 1e9
        st.metric("🏦 EtherFi TVL", f"${tvl_billions:.2f}B")
    else:
        st.metric("🏦 EtherFi TVL", "~$8B")

st.divider()

# ===== LEARNING MODE =====

st.subheader("🎓 Choose Your Learning Style")
mode = st.radio(
    "How would you like Eli to explain things?",
    ["🧒 Beginner - Simple explanations with analogies", 
     "👨‍💻 Developer - Technical details and smart contract concepts"],
    horizontal=False
)

explain_mode = "Beginner" if "Beginner" in mode else "Developer"

# ===== EXAMPLE QUESTIONS =====

with st.expander("💡 Not sure what to ask? Try these questions!"):
    st.markdown("""
    **Basics:**
    - What is EtherFi?
    - How does liquid staking work?
    - What's the difference between eETH and weETH?
    
    **Advanced:**
    - How does restaking earn extra rewards?
    - What are the risks of staking?
    - How does EigenLayer work with EtherFi?
    
    **Products:**
    - What is EtherFi Liquid?
    - How does EtherFi Cash work?
    - What are Liquid Vaults?
    """)

st.divider()

# ===== CHAT INTERFACE =====

st.subheader("💬 Chat with Eli")
user_question = st.text_input(
    "Ask your question:", 
    placeholder="e.g., What is liquid staking?",
    help="Type any question about EtherFi, DeFi, staking, or crypto!"
)

if user_question:
    with st.spinner("🤔 Eli is thinking..."):
        try:
            # Create the prompt with context
            prompt = f"""You are Eli, a friendly and knowledgeable AI tutor specializing in EtherFi and DeFi education.

EtherFi Context:
- EtherFi is the 2nd largest Restaking protocol with ~$8 Billion TVL
- Main products:
  * Staking: Users deposit ETH and receive eETH (liquid staking token)
  * Liquid: Automated DeFi vaults for earning yield (Liquid USD, Liquid ETH, Liquid BTC)
  * Cash: Crypto credit card that lets you spend crypto while keeping it as collateral
- eETH: Liquid staking token representing staked ETH + earned rewards
- weETH: Wrapped eETH, used as collateral in DeFi protocols like Aave
- Restaking: Staking ETH with EtherFi, then restaking into EigenLayer to secure additional networks and earn extra rewards

Your teaching approach:
- Mode: {explain_mode}
- If Beginner: Use simple language, real-world analogies, avoid technical jargon
- If Developer: Include technical details, smart contract concepts, architecture explanations
- Always be encouraging and make complex concepts approachable
- Use examples when helpful
- Break complex topics into digestible pieces

Question: {user_question}

Provide a clear, helpful answer that matches the selected mode. Keep it concise but informative (3-5 paragraphs max)."""

            # Call Claude API
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=800,
                messages=[{
                    "role": "user", 
                    "content": prompt
                }]
            )
            
            answer = response.content[0].text
            
            # Display answer
            st.markdown("### 🧠 Eli's Answer:")
            st.write(answer)
            
            # Follow-up suggestions
            with st.expander("🔍 Want to learn more?"):
                st.markdown("""
                **Related topics you might want to explore:**
                - Can you explain that in more detail?
                - What are the risks involved?
                - How does this compare to other protocols?
                - Can you give me a real-world example?
                """)
        
        except Exception as e:
            st.error(f"⚠️ Error: {str(e)}")
            st.info("Make sure your API key is correct and you have internet connection.")

st.divider()

# ===== STAKING CALCULATOR =====

st.subheader("📈 Staking Calculator")
st.write("Calculate how much you could earn by staking ETH with EtherFi!")

eth_amount = st.number_input(
    "How much ETH do you want to stake?", 
    min_value=0.0, 
    max_value=10000.0,
    step=0.1,
    value=0.0,
    help="Enter any amount - EtherFi accepts deposits of any size!"
)

if eth_amount > 0:
    # Use estimated APR (Annual Percentage Rate)
    apr = 6.0  # Estimated 6% APR for EtherFi staking
    
    # Calculate rewards
    yearly_reward_eth = eth_amount * (apr / 100)
    monthly_reward_eth = yearly_reward_eth / 12
    
    # Calculate USD value if we have ETH price
    if eth_price:
        yearly_reward_usd = yearly_reward_eth * eth_price
        monthly_reward_usd = monthly_reward_eth * eth_price
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.success(f"💰 **Yearly Rewards**")
            st.write(f"**{yearly_reward_eth:.4f} ETH**")
            st.write(f"≈ ${yearly_reward_usd:,.2f} USD")
        
        with col2:
            st.info(f"📅 **Monthly Rewards**")
            st.write(f"**{monthly_reward_eth:.4f} ETH**")
            st.write(f"≈ ${monthly_reward_usd:,.2f} USD")
    else:
        st.success(f"💰 Estimated yearly reward: **{yearly_reward_eth:.4f} ETH**")
    
    st.caption("⚠️ Based on estimated 6% APR. Actual yields may vary based on network conditions and validator performance.")
    
    # Show additional info
    with st.expander("ℹ️ How does this work?"):
        st.markdown("""
        **What you get:**
        - **eETH tokens** representing your staked ETH + rewards
        - Your eETH **automatically increases in value** as you earn rewards
        - You can **use eETH in DeFi** while still earning staking rewards
        
        **Restaking bonus:**
        - Your ETH is also restaked into EigenLayer
        - This secures additional networks
        - You earn **extra rewards** on top of regular staking
        
        **Flexibility:**
        - eETH is **liquid** - you can trade or use it anytime
        - No need to run your own validator
        - No 32 ETH minimum requirement
        """)

st.divider()

# ===== QUIZ SECTION (BONUS) =====

st.subheader("🎮 Test Your Knowledge!")
st.write("Take a quick quiz to see what you've learned!")

# Quiz questions
quiz_questions = [
    {
        "question": "What does eETH represent?",
        "options": [
            "Your staked ETH plus earned rewards",
            "Ethereum Classic tokens",
            "Just regular ETH",
            "A governance token"
        ],
        "correct": 0,
        "explanation": "eETH is a liquid staking token that represents your staked ETH plus the rewards you've earned. Its value grows over time!"
    },
    {
        "question": "What is the main benefit of liquid staking?",
        "options": [
            "Lower transaction fees",
            "You keep liquidity while earning staking rewards",
            "Faster blockchain transactions",
            "Better security"
        ],
        "correct": 1,
        "explanation": "Liquid staking lets you earn staking rewards while still being able to use your assets in DeFi. You get eETH tokens that you can trade, use as collateral, or hold - all while earning!"
    },
    {
        "question": "What does 'restaking' mean in EtherFi?",
        "options": [
            "Withdrawing and staking again",
            "Staking on multiple blockchains",
            "Using your staked ETH to secure other protocols via EigenLayer",
            "Converting eETH back to ETH"
        ],
        "correct": 2,
        "explanation": "Restaking means your staked ETH helps secure additional protocols through EigenLayer. This lets you earn extra rewards on top of regular staking rewards!"
    }
]

# Initialize session state for quiz
if 'quiz_score' not in st.session_state:
    st.session_state.quiz_score = 0
if 'answered_questions' not in st.session_state:
    st.session_state.answered_questions = set()

# Display quiz
for i, q in enumerate(quiz_questions):
    with st.expander(f"📝 Question {i+1}: {q['question']}"):
        answer = st.radio(
            "Choose your answer:",
            q["options"],
            key=f"quiz_q{i}"
        )
        
        if st.button(f"Check Answer", key=f"check{i}"):
            if q["options"].index(answer) == q["correct"]:
                st.success(f"✅ Correct! {q['explanation']}")
                if i not in st.session_state.answered_questions:
                    st.session_state.quiz_score += 1
                    st.session_state.answered_questions.add(i)
                st.balloons()
            else:
                st.error(f"❌ Not quite! {q['explanation']}")
                correct_answer = q["options"][q["correct"]]
                st.info(f"💡 The correct answer is: **{correct_answer}**")

# Show score
if len(st.session_state.answered_questions) > 0:
    st.metric(
        "🏆 Your Quiz Score", 
        f"{st.session_state.quiz_score}/{len(quiz_questions)}"
    )
    
    if st.session_state.quiz_score == len(quiz_questions):
        st.success("🎉 Perfect score! You're a DeFi expert!")
    elif st.session_state.quiz_score >= len(quiz_questions) * 0.7:
        st.success("💪 Great job! You really understand EtherFi!")
    else:
        st.info("📚 Keep learning! Try chatting with Eli to learn more.")

st.divider()

# ===== FOOTER =====

st.caption("🤖 Powered by Claude AI | 💡 Built for ASU Hackathon")
st.caption("⚠️ This is an educational tool. Always do your own research before investing.")

# Optional: Add a feedback section
with st.expander("📣 Give Feedback"):
    feedback = st.text_area("How can we improve Eli?", height=100)
    if st.button("Submit Feedback"):
        st.success("Thanks for your feedback! 🙏")