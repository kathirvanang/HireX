import { useEffect, useState } from "react";

import {
  Code2,
  ExternalLink,
  UserRound,
  MapPin,
  Save,
  LoaderCircle,
} from "lucide-react";

import api from "../services/api";
import "./profile.css";

function Profile_() {
  const [profile, setProfile] = useState({
    username: "",
    email: "",
    full_name: "",
    bio: "",
    location: "",
    github_url: "",
    linkedin_url: "",
  });

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      const response = await api.get("auth/profile/");
      setProfile(response.data);
    } catch (err) {
      setError("Unable to load profile. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;

    setProfile((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setSaving(true);
    setMessage("");
    setError("");

    try {
      const response = await api.patch("auth/profile/", {
        full_name: profile.full_name,
        bio: profile.bio,
        location: profile.location,
        github_url: profile.github_url,
        linkedin_url: profile.linkedin_url,
      });

      setProfile(response.data);
      setMessage("Profile updated successfully!");
    } catch (err) {
      setError(
        err.response?.data
          ? JSON.stringify(err.response.data)
          : "Unable to update profile."
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="profile-loading">
        Loading profile...
      </div>
    );
  }

  return (
    <div className="profile-page">

      <div className="profile-header">
        <div>
          <span className="profile-eyebrow">
            ACCOUNT MANAGEMENT
          </span>

          <h1>My Profile</h1>

          <p>
            Manage your personal information and professional links.
          </p>
        </div>

        <div className="profile-avatar">
          <UserRound size={34} />
        </div>
      </div>

      <form onSubmit={handleSubmit}>

        <div className="profile-card">

          <div className="profile-card-heading">
            <div>
              <h2>Personal Information</h2>
              <p>Your basic account details</p>
            </div>
          </div>

          <div className="profile-grid">

            <div className="profile-field">
              <label>Username</label>

              <input
                type="text"
                value={profile.username}
                readOnly
              />
            </div>

            <div className="profile-field">
              <label>Email Address</label>

              <input
                type="email"
                value={profile.email}
                readOnly
              />
            </div>

            <div className="profile-field">
              <label>Full Name</label>

              <input
                type="text"
                name="full_name"
                value={profile.full_name}
                onChange={handleChange}
                placeholder="Enter your full name"
              />
            </div>

            <div className="profile-field">
              <label>
                <MapPin size={15} />
                Location
              </label>

              <input
                type="text"
                name="location"
                value={profile.location}
                onChange={handleChange}
                placeholder="Enter your location"
              />
            </div>

            <div className="profile-field full-width">
              <label>Bio</label>

              <textarea
                name="bio"
                value={profile.bio}
                onChange={handleChange}
                placeholder="Tell us about yourself..."
                rows={4}
              />
            </div>

          </div>
        </div>

        <div className="profile-card">

          <div className="profile-card-heading">
            <div>
              <h2>Professional Links</h2>
              <p>Connect your professional profiles</p>
            </div>
          </div>

          <div className="profile-grid">

            <div className="profile-field">
              <label>
                <Code2 size={16} />
                GitHub URL
              </label>

              <input
                type="url"
                name="github_url"
                value={profile.github_url}
                onChange={handleChange}
                placeholder="https://github.com/username"
              />
            </div>

            <div className="profile-field">
              <label>
                <ExternalLink size={16} />
                LinkedIn URL
              </label>

              <input
                type="url"
                name="linkedin_url"
                value={profile.linkedin_url}
                onChange={handleChange}
                placeholder="https://linkedin.com/in/username"
              />
            </div>

          </div>
        </div>

        {message && (
          <div className="profile-success">
            {message}
          </div>
        )}

        {error && (
          <div className="profile-error">
            {error}
          </div>
        )}

        <div className="profile-actions">

          <button type="submit" disabled={saving}>
            {saving ? (
              <>
                <LoaderCircle
                  size={17}
                  className="profile-spinner"
                />
                Saving...
              </>
            ) : (
              <>
                <Save size={17} />
                Save Changes
              </>
            )}
          </button>

        </div>

      </form>
    </div>
  );
}

export default Profile_;