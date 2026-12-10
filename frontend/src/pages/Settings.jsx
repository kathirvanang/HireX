import { useEffect, useState } from "react";
import api from "../services/api";
import {
  UserRound,
  Bell,
  BriefcaseBusiness,
  BookOpen,
  ShieldCheck,
  Save,
  LockKeyhole,
  Eye,
  EyeOff,
  KeyRound,
} from "lucide-react";
import "./Settings.css";

function Settings() {
  const [profile, setProfile] = useState({
    username: "",
    email: "",
  });

  const [preferences, setPreferences] = useState({
    emailNotifications: true,
    jobNotifications: true,
    roadmapNotifications: true,
  });

  const [passwordData, setPasswordData] = useState({
    old_password: "",
    new_password: "",
    confirm_password: "",
  });

  const [showPasswords, setShowPasswords] = useState({
    old_password: false,
    new_password: false,
    confirm_password: false,
  });

  const [passwordMessage, setPasswordMessage] = useState({
    type: "",
    text: "",
  });

  const [passwordSaving, setPasswordSaving] = useState(false);

  const [message, setMessage] = useState("");
  const [messageType, setMessageType] = useState("");

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  // Load settings when component mounts

  useEffect(() => {
    fetchSettings();
  }, []);

  // Fetch profile and notification preferences

  const fetchSettings = async () => {
    setLoading(true);
    setMessage("");
    setMessageType("");

    // Fetch profile separately

    try {
      const profileResponse = await api.get("auth/profile/");

      setProfile({
        username: profileResponse.data.username || "",
        email: profileResponse.data.email || "",
      });

    } catch (error) {
      console.error("Profile API Error:", error);
    }

    // Fetch notification preferences separately

    try {
      const response = await api.get(
        "auth/notification-preferences/"
      );

      const data = response.data;

      setPreferences({
        emailNotifications:
          data.email_notifications ?? true,

        jobNotifications:
          data.job_notifications ?? true,

        roadmapNotifications:
          data.roadmap_notifications ?? true,
      });

    } catch (error) {
      console.error("Notification GET API Error:", error);

      setMessage(
        error.response?.data?.detail ||
        "Unable to load notification preferences."
      );

      setMessageType("error");

    } finally {
      setLoading(false);
    }
  };

  // Toggle notification settings

  const handleToggle = (name) => {
    setPreferences((prev) => ({
      ...prev,
      [name]: !prev[name],
    }));

    setMessage("");
    setMessageType("");
  };

  // Save notification preferences to database

  const handleSave = async () => {
    if (loading || saving) return;

    setSaving(true);
    setMessage("");
    setMessageType("");

    const payload = {
      email_notifications: preferences.emailNotifications,
      job_notifications: preferences.jobNotifications,
      roadmap_notifications: preferences.roadmapNotifications,
    };

    try {
      const response = await api.patch(
        "auth/notification-preferences/",
        payload
      );

      const data = response.data;

      // Update frontend state using server response

      setPreferences({
        emailNotifications:
          data.email_notifications ?? payload.email_notifications,

        jobNotifications:
          data.job_notifications ?? payload.job_notifications,

        roadmapNotifications:
          data.roadmap_notifications ?? payload.roadmap_notifications,
      });

      setMessage("Notification preferences saved successfully!");
      setMessageType("success");

    } catch (error) {
      console.error("Notification PATCH API Error:", error);

      const errorData = error.response?.data;

      let errorMessage =
        "Unable to save preferences. Please try again.";

      if (errorData) {
        if (errorData.detail) {
          errorMessage = errorData.detail;
        } else {
          errorMessage = Object.values(errorData)
            .flat()
            .join(" ");
        }
      }

      setMessage(errorMessage);
      setMessageType("error");

    } finally {
      setSaving(false);
    }
  };

  // Password input change

  const handlePasswordInput = (e) => {
    const { name, value } = e.target;

    setPasswordData((prev) => ({
      ...prev,
      [name]: value,
    }));

    setPasswordMessage({
      type: "",
      text: "",
    });
  };

  // Show / Hide password

  const togglePasswordVisibility = (name) => {
    setShowPasswords((prev) => ({
      ...prev,
      [name]: !prev[name],
    }));
  };

  // Change password API

  const handlePasswordChange = async (e) => {
    e.preventDefault();

    setPasswordMessage({
      type: "",
      text: "",
    });

    if (
      !passwordData.old_password ||
      !passwordData.new_password ||
      !passwordData.confirm_password
    ) {
      setPasswordMessage({
        type: "error",
        text: "Please fill in all password fields.",
      });
      return;
    }

    if (passwordData.new_password.length < 8) {
      setPasswordMessage({
        type: "error",
        text: "New password must contain at least 8 characters.",
      });
      return;
    }

    if (
      passwordData.new_password !==
      passwordData.confirm_password
    ) {
      setPasswordMessage({
        type: "error",
        text: "New password and confirm password do not match.",
      });
      return;
    }

    setPasswordSaving(true);

    try {
      const response = await api.post(
        "auth/change-password/",
        passwordData
      );

      if (response.data.token) {
        localStorage.setItem("token", response.data.token);
      }

      setPasswordMessage({
        type: "success",
        text:
          response.data.message ||
          "Password changed successfully!",
      });

      setPasswordData({
        old_password: "",
        new_password: "",
        confirm_password: "",
      });

      setShowPasswords({
        old_password: false,
        new_password: false,
        confirm_password: false,
      });

    } catch (error) {
      const errorData = error.response?.data;

      let errorText =
        "Unable to change password. Please try again.";

      if (errorData) {
        errorText = Object.values(errorData)
          .flat()
          .join(" ");
      }

      setPasswordMessage({
        type: "error",
        text: errorText,
      });

    } finally {
      setPasswordSaving(false);
    }
  };

  return (
    <div className="settings-page">

      {/* Header */}

      <div className="settings-header">
        <div>
          <span className="settings-eyebrow">
            ACCOUNT MANAGEMENT
          </span>

          <h1>Account Settings</h1>

          <p>
            Manage your HireX account and notification preferences.
          </p>
        </div>

        <div className="settings-header-icon">
          <ShieldCheck size={30} />
        </div>
      </div>

      {/* Account Information */}

      <div className="settings-card">

        <div className="settings-card-heading">
          <UserRound size={21} />

          <div>
            <h2>Account Information</h2>
            <p>Your registered account details</p>
          </div>
        </div>

        {loading ? (
          <p>Loading account information...</p>
        ) : (
          <div className="settings-account-grid">

            <div className="settings-field">
              <label>Username</label>

              <input
                type="text"
                value={profile.username}
                readOnly
              />
            </div>

            <div className="settings-field">
              <label>Email Address</label>

              <input
                type="email"
                value={profile.email}
                readOnly
              />
            </div>

          </div>
        )}

        <p className="settings-note">
          To update your personal information, visit the Profile page.
        </p>

      </div>

      {/* Notification Preferences */}

      <div className="settings-card">

        <div className="settings-card-heading">
          <Bell size={21} />

          <div>
            <h2>Notification Preferences</h2>
            <p>Choose your preferred notification settings</p>
          </div>
        </div>

        {loading ? (
          <p>Loading notification preferences...</p>
        ) : (
          <>
            {/* Email Notifications */}

            <div className="settings-option">

              <div className="settings-option-info">
                <Bell size={20} />

                <div>
                  <h3>Email Notifications</h3>
                  <p>General account notification preference</p>
                </div>
              </div>

              <label className="settings-switch">
                <input
                  type="checkbox"
                  checked={preferences.emailNotifications}
                  onChange={() =>
                    handleToggle("emailNotifications")
                  }
                />

                <span className="settings-slider"></span>
              </label>

            </div>

            {/* Job Recommendations */}

            <div className="settings-option">

              <div className="settings-option-info">
                <BriefcaseBusiness size={20} />

                <div>
                  <h3>Job Recommendations</h3>
                  <p>Notifications about relevant job opportunities</p>
                </div>
              </div>

              <label className="settings-switch">
                <input
                  type="checkbox"
                  checked={preferences.jobNotifications}
                  onChange={() =>
                    handleToggle("jobNotifications")
                  }
                />

                <span className="settings-slider"></span>
              </label>

            </div>

            {/* Learning Roadmap */}

            <div className="settings-option">

              <div className="settings-option-info">
                <BookOpen size={20} />

                <div>
                  <h3>Learning Roadmap Updates</h3>
                  <p>Updates related to your learning progress</p>
                </div>
              </div>

              <label className="settings-switch">
                <input
                  type="checkbox"
                  checked={preferences.roadmapNotifications}
                  onChange={() =>
                    handleToggle("roadmapNotifications")
                  }
                />

                <span className="settings-slider"></span>
              </label>

            </div>
          </>
        )}

      </div>

      {/* Security - Change Password */}

      <div className="settings-card settings-security-card">

        <div className="settings-card-heading">
          <LockKeyhole size={22} />

          <div>
            <h2>Security & Password</h2>
            <p>Keep your HireX account secure</p>
          </div>
        </div>

        <div className="settings-security-info">
          <KeyRound size={19} />

          <p>
            Update your password regularly to help protect your account.
          </p>
        </div>

        <form
          className="settings-password-form"
          onSubmit={handlePasswordChange}
        >

          <div className="settings-password-grid">

            {/* Current Password */}

            <div className="settings-field">

              <label htmlFor="old_password">
                Current Password
              </label>

              <div className="settings-password-input-wrap">

                <input
                  id="old_password"
                  type={
                    showPasswords.old_password
                      ? "text"
                      : "password"
                  }
                  name="old_password"
                  placeholder="Enter current password"
                  value={passwordData.old_password}
                  onChange={handlePasswordInput}
                  autoComplete="current-password"
                  required
                />

                <button
                  type="button"
                  className="password-visibility-btn"
                  onClick={() =>
                    togglePasswordVisibility("old_password")
                  }
                  aria-label="Toggle current password visibility"
                >
                  {showPasswords.old_password
                    ? <EyeOff size={19} />
                    : <Eye size={19} />
                  }
                </button>

              </div>
            </div>

            {/* New Password */}

            <div className="settings-field">

              <label htmlFor="new_password">
                New Password
              </label>

              <div className="settings-password-input-wrap">

                <input
                  id="new_password"
                  type={
                    showPasswords.new_password
                      ? "text"
                      : "password"
                  }
                  name="new_password"
                  placeholder="Enter new password"
                  value={passwordData.new_password}
                  onChange={handlePasswordInput}
                  autoComplete="new-password"
                  minLength={8}
                  required
                />

                <button
                  type="button"
                  className="password-visibility-btn"
                  onClick={() =>
                    togglePasswordVisibility("new_password")
                  }
                  aria-label="Toggle new password visibility"
                >
                  {showPasswords.new_password
                    ? <EyeOff size={19} />
                    : <Eye size={19} />
                  }
                </button>

              </div>
            </div>

            {/* Confirm Password */}

            <div className="settings-field">

              <label htmlFor="confirm_password">
                Confirm New Password
              </label>

              <div className="settings-password-input-wrap">

                <input
                  id="confirm_password"
                  type={
                    showPasswords.confirm_password
                      ? "text"
                      : "password"
                  }
                  name="confirm_password"
                  placeholder="Confirm new password"
                  value={passwordData.confirm_password}
                  onChange={handlePasswordInput}
                  autoComplete="new-password"
                  minLength={8}
                  required
                />

                <button
                  type="button"
                  className="password-visibility-btn"
                  onClick={() =>
                    togglePasswordVisibility("confirm_password")
                  }
                  aria-label="Toggle confirm password visibility"
                >
                  {showPasswords.confirm_password
                    ? <EyeOff size={19} />
                    : <Eye size={19} />
                  }
                </button>

              </div>
            </div>

          </div>

          <p className="settings-password-hint">
            <ShieldCheck size={15} />
            Use at least 8 characters for your new password.
          </p>

          {passwordMessage.text && (
            <div
              className={`settings-feedback ${
                passwordMessage.type === "success"
                  ? "settings-feedback-success"
                  : "settings-feedback-error"
              }`}
              role="status"
              aria-live="polite"
            >
              {passwordMessage.text}
            </div>
          )}

          <div className="settings-password-actions">

            <button
              type="submit"
              className="settings-password-submit"
              disabled={passwordSaving}
            >
              <LockKeyhole size={17} />

              {passwordSaving
                ? "Updating Password..."
                : "Update Password"
              }
            </button>

          </div>

        </form>

      </div>

      {/* Notification Save Message */}

      {message && (
        <div
          className={
            messageType === "success"
              ? "settings-success"
              : "settings-feedback settings-feedback-error"
          }
          role="status"
          aria-live="polite"
        >
          {message}
        </div>
      )}

      {/* Save Preferences */}

      <div className="settings-actions">

        <button
          type="button"
          onClick={handleSave}
          disabled={saving || loading}
        >
          <Save size={17} />

          {saving
            ? "Saving Preferences..."
            : "Save Preferences"
          }
        </button>

      </div>

    </div>
  );
}

export default Settings;