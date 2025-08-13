-- Table for storing Copilot FAQs
CREATE TABLE CopilotFAQ (
    id NVARCHAR(4) PRIMARY KEY,
    question NVARCHAR(MAX),
    answer NVARCHAR(MAX)
);

-- Seed data in English
INSERT INTO CopilotFAQ (id, question, answer) VALUES (N'0001', N'What is Microsoft Copilot?', N'Microsoft Copilot is an AI-powered assistant integrated into Microsoft 365 apps and services, designed to improve productivity by generating content, summarizing information, automating tasks, and answering questions.');
INSERT INTO CopilotFAQ (id, question, answer) VALUES (N'0002', N'Which apps support Copilot?', N'Copilot is available in apps such as Word, Excel, PowerPoint, Outlook, and Teams, depending on your subscription and organizational settings.');
INSERT INTO CopilotFAQ (id, question, answer) VALUES (N'0003', N'How does Copilot work?', N'Copilot uses advanced AI models to understand your context and generates relevant suggestions, summaries, or actions based on your input and the data in your documents and emails.');
INSERT INTO CopilotFAQ (id, question, answer) VALUES (N'0004', N'Is my data safe when using Copilot?', N'Yes. Microsoft Copilot adheres to strict data privacy and security standards. Your data is not used to train public models and complies with enterprise-grade security protocols.');
INSERT INTO CopilotFAQ (id, question, answer) VALUES (N'0005', N'Can I customize Copilot’s responses?', N'You cannot directly customize Copilot’s responses, but you can improve accuracy by providing clear instructions and context. The more specific your input, the better the output.');
INSERT INTO CopilotFAQ (id, question, answer) VALUES (N'0006', N'Do I need an internet connection to use Copilot?', N'Yes. Copilot requires an internet connection to access cloud-based AI services and provide real-time assistance.');
INSERT INTO CopilotFAQ (id, question, answer) VALUES (N'0007', N'Does Copilot support all languages?', N'Copilot supports many languages, though availability may vary by app and region. Microsoft is continuously expanding language support.');
INSERT INTO CopilotFAQ (id, question, answer) VALUES (N'0008', N'How can I access Copilot in Microsoft 365?', N'If Copilot is enabled in your organization, its features will appear within supported apps. A Microsoft 365 subscription that includes Copilot may be required.');
INSERT INTO CopilotFAQ (id, question, answer) VALUES (N'0009', N'Can Copilot help with coding?', N'Yes. In environments like GitHub Copilot and Copilot in Visual Studio, it can help with code generation, debugging, and learning programming concepts.');
INSERT INTO CopilotFAQ (id, question, answer) VALUES (N'0010', N'Who should I contact for support with Copilot?', N'For setup, troubleshooting, and feature usage, contact your IT administrator or Microsoft Support.');